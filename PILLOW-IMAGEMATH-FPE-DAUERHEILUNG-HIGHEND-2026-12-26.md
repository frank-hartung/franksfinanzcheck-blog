# Pillow: ImageMath-Ganzzahldivision löst eine Hardware-Ausnahme aus · Dauerheilung auf Highend-Niveau, 26.12.2026

**Ausgangslage:** Gemeldet wurde *„Pillow: ImageMath integer division and
modulo can trigger a hardware exception“* (Code-Scanning-Alert Nr. 89) mit
einem Dreizeiler, der auf dem ausgelieferten Pin `pillow==13.0.0` sofort
zuschlägt:

```
Floating point exception (core dumped)      → Exit 136 = 128 + SIGFPE
==ERROR: AddressSanitizer: FPE on unknown address ... in mod_I
    #0 mod_I    src/_imagingmath.c:126
    #1 _binop   src/_imagingmath.c:247
```

**Ergebnis:** Die Falle ist im laufenden Prozess geschlossen – mit der
**exakten Semantik des Upstream-Fixes**, nicht mit einer Notbremse. Jedes
Pillow-nutzende Modul härtet vor dem ersten Zugriff; eine Wache mit fünf
Regeln prüft Härtung, C-Ebene, Pin, Vertrag und eine **Eichprobe in
Kindprozessen** bei jedem Push; ein Vertrag in `data/` macht den späteren
Pin-Wechsel zur Pflicht statt zur Erinnerung. **16 Module** sind gehärtet,
**0** Produktivdateien benutzen `ImageMath`, **815** Python-Dateien werden
gemessen, **61** Vertragstests und **53** Selbsttestfälle halten das fest.

> Dieser Bericht ist der Wahrheitsort für Alert Nr. 89. Er ergänzt
> `CODE-SCANNING-ALERT-87-REDAUERHEILUNG-HIGHEND-2026-10-26.md` (Wachen-Klasse),
> `ABHAENGIGKEITS-SICHERHEIT-PREMIUM-2026-10-24.md` (Pin/Audit) und
> `SICHERHEITSAUDIT-PREMIUM-2026-10-14.md` (Findings F-01…F-10).

---

## 1 · Der Befund ist echt – und ein Bild genügt als Auslöser

Nachgestellt am 26.12.2026 in einer isolierten Umgebung mit dem ausgelieferten
Pin:

```python
from PIL import Image, ImageMath
a = Image.new("I", (1, 1)); a.putpixel((0, 0), -2147483648)   # INT32_MIN
b = Image.new("I", (1, 1)); b.putpixel((0, 0), -1)
ImageMath.lambda_eval(lambda args: args["a"] % args["b"], a=a, b=b)
# → Floating point exception (core dumped) · Shell-Exit 136
```

Die Ursache steht in `src/_imagingmath.c` der Fassung 13.0.0. Geprüft wird
dort ausschließlich der Divisor **null**:

```c
#define DIV_I(type, v1, v2) ((v2) != 0) ? (v1) / (v2) : 0
#define MOD_I(type, v1, v2) ((v2) != 0) ? (v1) % (v2) : 0
```

`INT32_MIN / -1` ist in 32 Bit nicht darstellbar. Auf x86 löst `idiv` dafür
eine **Division-Overflow-Ausnahme** aus (`#DE` → `SIGFPE`). Die Ausnahme
entsteht unterhalb von Python: kein Traceback, kein `try/except`, kein
`atexit` – der Prozess ist tot, das Speicherabbild liegt auf der Platte.
Ein zweiter Weg führt über die andere Seite: `-2147483648 % bild` mit einem
Bild, das `-1` enthält, stürzt genauso ab (nachgemessen: Exit 136). Der
Dividend ist dort eine Konstante, der Divisor ein Bild – beide Richtungen sind
erreichbar. Ein Modus-„I“-Bild ist aus einer gewöhnlichen TIFF-Datei
herstellbar; der Auslöser ist damit **eine Bilddatei**, kein Quelltext.

Warum das diesen Blog trifft, obwohl hier niemand `ImageMath` benutzt: Der
Bildpfad ist real und läuft in rund 90 Workflows – Cover rendern und prüfen
(`generate_covers.py`, `check_covers.py`, `cover_render_check.py`,
`image_optimizer.py`, `social_images.py`), PWA-Icons
(`generate_pwa_icons.py`), Marken-Artefakte (`bake_brand.py`), KI-Herkunft
und -Markierung (`ki_*.py`). Diese Werkzeuge lesen Dateien, die aus
Generatorläufen, aus Fremdquellen und aus Pull Requests stammen. Ein Absturz
dort ist kein kaputter Test, sondern ein toter Runner – und ein Core-Dump ist
ein Speicherabbild eines CI-Laufs.

---

## 2 · Warum „Pin bumpen“ hier keine Heilung ist

Die naheliegende Antwort – auf die geheilte Fassung wechseln – ist am
26.12.2026 **nicht möglich**:

| Prüfung | Ergebnis |
|---|---|
| Neueste PyPI-Freigabe (`pip index versions pillow`) | **13.0.0** – der ausgelieferte Pin |
| Upstream-Fix | `python-pillow/Pillow#10641`, Commit `f1d7ae1750` vom **27.11.2026** – nur auf `main` |
| Nachtrag auf `main` (23.12.2026) | `neg`/`abs` von `INT32_MIN`, Schiebeweiten ≥ 32 und negative Schiebeweite, Bereichsprüfung für `add`/`sub`/`mul` |
| Freigabe mit diesem Fix | **keine** (`upstream.fix_in_freigabe: null` im Vertrag) |

Eine Dependabot-Korrektur kann es hier also nicht geben. Genauso wenig hilft
„beobachten“: Solange niemand den Bildpfad anfasst, passiert nichts – und in
dem Moment, in dem jemand `ImageMath` für eine Maske, eine Differenz oder
einen Kontrastlauf benutzt, stirbt der Lauf ohne Vorwarnung. Beides ist keine
Dauerheilung. Deshalb wird die Falle dort geschlossen, wo sie zuschlägt: im
Prozess.

---

## 3 · Die Heilung: Semantik statt Notbremse

`scripts/pillow_haertung.py` ersetzt `PIL.ImageMath._Operand.apply` – die
einzige Methode, durch die **jeder** Python-Weg läuft (`lambda_eval`,
`unsafe_eval`, `eval`, alle Operatoren, auch die reflektierten). Für Division
und Modulo auf Modus „I“ rechnet es pixelweise in Python, nach genau den
Regeln, die der Upstream-Fix in C festschreibt:

| Fall | Upstream-Fix (`main`) | Härtung hier |
|---|---|---|
| `v2 == 0` | `0` | `0` |
| `v1 == INT32_MIN`, `v2 == -1` (Division) | `INT32_MIN` | `INT32_MIN` |
| `v2 == -1` (Modulo) | `0` | `0` |
| sonst Division | C-Division, **Richtung Null** (`-7/2 = -3`) | `c_div_i` |
| sonst Modulo | C-Rest, **Vorzeichen des Dividenden** (`-7%2 = -1`) | `c_mod_i` |
| Dividend ist eine Konstante (`7 % bild`, `INT32_MIN % bild`) | derselbe Weg, Modus aus dem Bild | `__rmod__`/`__rtruediv__` laufen durch dieselbe Härtung |

Kein Aufrufer muss etwas ändern, kein Ergebnis weicht ab – das ist der
Unterschied zwischen einer Reparatur und einem Verbot. Die Eichprobe belegt
es: ohne Härtung Exit 136, mit Härtung `mod = 0`, `div = -2147483648`.

Drei Eigenschaften machen daraus eine Wache statt eines Provisoriums:

1. **Fail-closed bei API-Drift.** Beim Installieren wird die Form geprüft
   (Parameter `self, op, im1, im2, mode`, `_Operand__fixup` vorhanden). Weicht
   eine künftige Pillow-Fassung ab, wirft `installiere()` einen
   `ImageMathSicherheitsFehler` – die Härtung schweigt nicht, sie meldet sich.
   Der Vertragstest friert genau diesen Pfad ein.
2. **Kein Speicherabbild.** `RLIMIT_CORE` wird auf 0 gesenkt (nur gesenkt,
   nie gehoben). Ein künftiger C-Fehler tötet den Prozess danach, aber er
   hinterlässt kein Abbild des Laufs auf der Platte.
3. **Diagnose statt Stille.** `faulthandler` schreibt bei harten Signalen den
   C-Stack nach stderr. Ein Befund hat damit eine Fundstelle.

Bewusst **nicht** Teil dieser Datei: `neg`/`abs` von `INT32_MIN`, Überläufe
von `add`/`sub`/`mul` und Schiebeweiten ≥ 32. Sie sind ebenfalls undefiniert,
lösen auf x86 aber keine Hardware-Ausnahme aus; sie kommen mit derselben
Upstream-Serie und werden über den Pin nachgezogen (Abschnitt 5). Diese
Grenze steht im Modulkopf und in `SECURITY.md`.

---

## 4 · Die Wache: fünf Regeln, drei Exit-Codes

`scripts/pillow_wache.py` prüft bei jedem Push **ohne Netz, ohne SARIF, ohne
Alert-API**:

| Regel | Prüft | Wie |
|---|---|---|
| **P0-SYNTAX** | Ein Python-Modul ist nicht lesbar oder nicht parsebar. | fail-closed – unlesbar ist ein Befund, nie „sauber“ |
| **P1-C-ENGINE** | Direkter Zugriff auf `PIL._imagingmath` – auch über `importlib.import_module`/`__import__`. | AST; dieser Weg würde jede Python-Ebene und damit die Härtung umgehen |
| **P2-HAERTUNG** | Jedes Modul, das Pillow importiert, ruft `pillow_haertung.installiere()` – und zwar **vor** dem ersten `PIL`-Import auf Modulebene; importiert allein genügt nicht. | AST, Reihenfolge über Zeilennummern; genau zwei Ausnahmen (Härtung, Wache selbst) |
| **P3-VERTRAG** | `data/pillow_schutz_vertrag.json` ist vollständig; der ausgelieferte Pin aus `requirements-ci.txt` ist exakt und steht als betroffen im Vertrag – **oder**, sobald `fix_in_freigabe` gesetzt ist, ist der Pin mindestens diese Fassung. | Vertragsleser + Versionsvergleich |
| **P4-LAUFZEIT** | Die Meldung läuft zweimal in Kindprozessen: mit Härtung (muss durchlaufen und `MOD [0, 0]` / `DIV [INT32_MIN, -7]` liefern) und ohne. Absturz mit Signal 8 = Umgebung betroffen, Härtung trägt. Läuft der zweite Lauf durch = Umgebung geheilt – dann muss der Vertrag die Freigabe nennen und der Pin nachgezogen sein. | `subprocess` mit eigener `RLIMIT_CORE=0`, kein Shell, kein Testprozess |

Exit-Codes sind Klassen, keine Stimmungen (dieselbe Systematik wie C34):

| Exit | Bedeutung | Reaktion |
|---|---|---|
| **0** | sauber | – |
| **1** | Befund | Härtungszeile nachziehen bzw. Pin/Vertrag korrigieren |
| **2** | Störung (Pillow fehlt, Eichprobe nicht ausführbar, Werkzeugfehler) | **rot**, nicht grün: ungeprüft ist nicht sauber |

**Der wichtigste Punkt ist P4.** Eine statische Prüfung kann beweisen, dass
die Härtungszeile da ist – nicht, dass sie wirkt. P4 beweist die Wirkung an
der Meldung selbst, und sie dreht sich automatisch mit: Sobald eine
Pillow-Fassung den Fix enthält und der Pin sie zieht, stürzt die Gegenprobe
nicht mehr ab – die Wache wird dann rot, bis der Vertrag die Freigabe nennt.
Ein vergessener Pin-Wechsel ist damit kein stiller Zustand mehr.

---

## 5 · Der Vertrag: der Schließpfad ist maschinenlesbar

`data/pillow_schutz_vertrag.json` führt den Fall als Datensatz: Paket,
betroffene Pins, Upstream-PR samt Commit-Liste, Härtungsmodul, Wache,
Gefahrenklasse (Signal, Fundstelle, Auslöser, Wirkung), **Besitzer** und
**Schließpfad** – die Anforderung aus D12 („ein Alarm braucht Besitzer und
Schließpfad“), hier als prüfbares Objekt statt als Absatz.

Der Wechsel ist ein Einzeiler, aber kein freier Wille:

```
upstream.fix_in_freigabe: null  →  "13.1.0"      (Beispiel: die erste Freigabe mit #10641)
```

Danach verlangt **P3**, dass `requirements-ci.in` **und** `requirements-ci.txt`
mindestens diese Fassung nennen; bis dahin verlangt dieselbe Regel, dass der
ausgelieferte Pin als betroffen geführt ist. Wer eine unbekannte Fassung
einspielt, ohne den Vertrag zu pflegen, bekommt einen Befund – nicht eine
Warnung.

Seit der zweiten Runde (Abschnitt 12) ist der Vertrag mehr als eine Notiz: Er
führt die **GHSA-Kennungen** des Falls, einen **Freigabe-Radar** (P5) gegen
denselben Advisory-Feed, aus dem Dependabot den Alert führt, und die
**Rückbaupflicht** (P6) für den Tag, an dem der Pin den Fix selbst trägt. Die
Härtung ist eine Brücke, kein Denkmal: Sie liefert dieselbe Semantik wie der
Fix, aber sie darf nicht unbemerkt zur Dauerlösung werden, die niemand mehr
prüft.

---

## 6 · Der Bestand: 16 Module, ein Muster

Jedes Modul, das Pillow importiert, trägt denselben Block – **vor** dem ersten
`PIL`-Import, in beiden Aufrufarten (direkter Skriptstart und Paketimport aus
der Repo-Wurzel):

```python
if __package__:
    from scripts.pillow_haertung import installiere
else:
    from pillow_haertung import installiere
installiere()
```

| Bereich | Dateien |
|---|---|
| Cover und Bilder | `generate_covers.py`, `check_covers.py`, `cover_render_check.py`, `image_optimizer.py`, `social_images.py` |
| Marke und PWA | `bake_brand.py`, `generate_pwa_icons.py` |
| KI-Herkunft und Markierung | `ki_bild_markierung.py`, `ki_cover_herkunft.py`, `ki_cover_render_audit.py`, `ki_provenienz.py` |
| SEO-Gate | `schema_seo_gate.py` |
| Regressionstests mit Bilddaten | `tests/test_cover_render_determinismus.py`, `tests/test_ki_bild_markierung.py`, `tests/test_schema_seo_gate.py`, `tests/test_social_autopilot.py` |

Fehlt Pillow, gibt `installiere()` `False` zurück und der Prozess läuft
unverändert weiter – nachgemessen: `check_covers.py`, `generate_pwa_icons.py`
und `social_images.py` verhalten sich ohne Pillow exakt wie vorher (mit ihren
eigenen „Pillow fehlt“-Hinweisen). Es gibt also keinen neuen Zwang, und die
Härtung ist keine stille Voraussetzung.

---

## 7 · Verifikation (nachfahrbar, gemessen am 26.12.2026)

| Prüfung | Ergebnis |
|---|---|
| Meldung ohne Härtung (Pillow 13.0.0) | ❌ **Exit 136 · SIGFPE** – reproduziert, nicht zitiert |
| Meldung mit Härtung | ✅ Exit 0, `mod = 0`, `div = -2147483648` |
| `python3 scripts/pillow_haertung.py --selftest` | ✅ **22 Fälle** (Semantik-Tabelle, Operatoren, `unsafe_eval`, L-Modus, Größenbeschnitt, Fließkomma, Idempotenz, Core-Aus, Gegenprobe mit SIGFPE) |
| `python3 scripts/pillow_wache.py --selftest` | ✅ **31 Fälle** (P0–P6 positiv, Gegenproben, Vertrag, Radar, Rückbau, Bestand) · ohne Pillow 30 Fälle, dann fail-closed |
| `python3 scripts/pillow_wache.py` | ✅ **815 Python-Dateien, 0 Funde** · Pin 13.0.0 · Eichprobe: mit Härtung rc 0, ohne rc −8 |
| `python3 -m unittest scripts.tests.test_pillow_sicherheit` | ✅ **61 Tests** |
| `pillow_wache.py --online` (echter Advisory-Feed) | ✅ beide GHSA-Kennungen `first_patched_version: null` → „die Härtung trägt“, Exit 0 |
| `pillow_wache.py --advisory-datei` (Fix `13.1.0` simuliert) | ❌ **Exit 1** – Fund P5-FREIGABE mit vollständiger Nachzieh-Anweisung (Gegenprobe scharf) |
| Vertrag mit `haertung_aktiv: false` (Probe, danach zurückgesetzt) | ❌ **Exit 1** – 16× P6-RUECKBAU (Reste) **und** „Umgebung weiter betroffen“ (Polarität scharf) |
| `python3 -m unittest scripts.tests.test_ki_bild_markierung test_cover_render_determinismus test_schema_seo_gate` | ✅ **35 Tests** (9 + 7 + 19), unverändert grün nach der Härtung |
| `python3 scripts/skript_syntax_wache.py` | ✅ 808 Dateien, keine Syntaxfehler |
| `python3 scripts/wachen_vertrag.py` | ✅ 437 Skripte, 0 Funde |
| `python3 scripts/skills_vertrag.py` | ✅ 91 Skills, Kernbudget gehalten, 0 Befunde |
| `npm run deps:check` | ✅ 0 Fehler, 0 Warnungen |
| `python3 scripts/pillow_wache.py --json` | ✅ `laufzeit.mit_haertung.returncode = 0`, `laufzeit.ohne_haertung.signal = 8` |
| `hugo --destination public` | ⚠️ in dieser Umgebung nicht installiert (Hugo Extended fehlt) – der Build berührt keine der geänderten Dateien; Pfad `scripts/`, `data/pillow_schutz_vertrag.json` (gültiges YAML-freies JSON) |

Die Eichprobe ist der Kern dieser Matrix: Sie ist **kein** Testfall im
Testprozess. Ein `SIGFPE` würde den Runner töten, nicht den Test rot machen –
deshalb läuft sie ausschließlich in Kindprozessen, mit eigener
`RLIMIT_CORE=0` und ohne Shell.

---

## 8 · Nebenbefund: der Basisschnitt war blind (und niemand hätte es gesehen)

Beim Verdrahten der npm-Skripte fiel auf, dass **`package.json` und
`package-lock.json` im Basisschnitt kein gültiges JSON waren**:

```
package.json:397  Expected ',' or '}' after property value
    "jsdom": "^31.0.1",
    "lighthouse": "13.8.0"          ← Komma fehlt
    "jsdom": "^31.3.0",             ← derselbe Schlüssel doppelt
    "lighthouse": "13.7.0"
```

Das ist die Signatur eines Zusammenschnitts (zwei halbe `devDependencies`),
also genau die Klasse aus WF-6F7F/#783 – nur diesmal nicht in Python, sondern
in den Manifesten. Folge: **kein** `npm run …` war ausführbar, also auch kein
`deps:check`, kein `seo:check`, keine Testsuite. Die Wachen waren nicht rot,
sie waren nicht startbar.

Die Reparatur ist belegt, nicht geraten: Der Lock löst `jsdom 31.3.0` und
`lighthouse 13.8.0` auf (`node_modules/jsdom`, `node_modules/lighthouse`);
der jüngere Block bleibt, der ältere fällt weg, das Komma ist gesetzt.
Danach: `package.json` und `package-lock.json` parsen, `npm run deps:check`
meldet 0 Fehler, 0 Warnungen. Die Prüfung der Manifeste selbst bleibt Aufgabe
von `scripts/abhaengigkeits_wache.py` – dieser Befund ist dort als Lücke
benannt und gehört in deren eigenen Vorgang.

---

## 9 · Restrisiko, bewusst benannt

1. **Private API.** Die Härtung patcht `PIL.ImageMath._Operand.apply`. Das ist
   eine bewusste Wahl: Jeder Python-Weg läuft durch diese Methode. Der Preis
   ist eine Kopplung an eine private Form – deshalb prüft `installiere()` sie
   und scheitert laut. Ändert Pillow die Form, wird die Wache rot, nicht still.
2. **C-Ebene bleibt erreichbar.** Wer `PIL._imagingmath.binop(...)` selbst
   aufruft, umgeht jede Python-Ebene. **P1** verbietet den Import im
   Repository; außerhalb (fremde Bibliotheken) bleibt das eine Annahme, keine
   Garantie. Deshalb bleibt der Pin-Wechsel nötig, sobald er möglich ist.
3. **Andere UB-Klassen.** Siehe Abschnitt 3: `neg`/`abs`/`add`/`sub`/`mul`/
   Shifts sind undefiniert, lösen aber keine Hardware-Ausnahme aus. Sie werden
   über denselben Upstream-Strang geheilt (P3 erzwingt den Pin).
4. **Vendored Fremdcode.** `.claude/` (rund 900 Dateien fremder Skills) wird
   von P1/P2 nicht bewertet – wie bei CodeQL, dessen Quelltextbegriff ebenfalls
   nicht der ganze Vendoring-Baum ist. Wer dort Pillow benutzt, härtet selbst.
5. **Kein Ersatz für den Scanner.** P1–P4 prüfen die Struktur dieses Falls und
   seine Umgebung. Neue Pillow-Klassen bleiben Aufgabe von CodeQL und der
   Advisory-Datenbank (`npm run deps:audit`).

---

## 11 · Rückbau am 27.12.2026 (der Schließpfad ist zu Ende gegangen)

Der Vertrag nennt den Rückbau als Bedingung, nicht als Wunsch: „Die Umgebung
trägt den Fix selbst (P4 ohne Härtung sauber) ODER der Advisory-Feed meldet
eine gepatchte Fassung, die der Pin bereits führt." Beides ist eingetreten –
#1726 hat die Patchwerk-Freigabe `13.0.1` gebaut, hashgepinnt und ausgeliefert.

Vollzogen wurden genau die fünf Schritte aus `data/pillow_schutz_vertrag.json`:

| Schritt | Stand |
|---|---|
| `upstream.fix_in_freigabe` + `advisories[].fix_in_freigabe` = 13.0.1 | #1726 |
| `requirements-ci.in`/`.txt` auf 13.0.1 (hashgepinnt) | #1726, Formkorrektur 27.12. |
| `haertung_aktiv: false` | 27.12.2026 |
| Härtungsblock aus allen Modulen entfernt (12 Skripte, 4 Testmodule) | 27.12.2026 |
| Wache: P4 misst nur noch ohne Härtung, P6 muss still bleiben | 27.12.2026 |

`scripts/pillow_haertung.py` **bleibt** – nicht als Brücke, sondern als
Messwerkzeug: P4 fährt die Eichprobe weiter in Kindprozessen, und ohne
Härtung ist deren Ausgang die Messung des IST-Zustands (SIGFPE = Umgebung
verwundbar, sauber = Umgebung trägt den Fix). `pillow_haertung.installiere()`
existiert weiter, wird aber von keinem Modul mehr aufgerufen; P2 prüft jetzt
die **Abwesenheit** (Regel P6), damit ein Rest nicht stillschweigend wieder
scharf wird.

Nebenbefund, der dabei auffiel: der Pin aus #1726 stand als
`pillow==13.0.1 @ https://…` in `requirements-ci.txt` – keine gültige
PEP-508-Anforderung. pip brach damit **jede** Installation ab („Invalid
requirement"), zwölf Workflows gleichzeitig, auf `main` wie in jedem PR. Die
Meldung „Abhängigkeiten installieren" sah nach Netzproblem aus. Korrigiert auf
`pillow @ https://…`, abgesichert durch `test_jede_anforderung_ist_gueltig`.

## 10 · Geänderte und neue Dateien

| Datei | Art | Inhalt |
|---|---|---|
| `scripts/pillow_haertung.py` | **neu** | Prozess-Härtung mit Fix-Semantik, Core-Aus, `faulthandler`, API-Formprüfung, Eichprobe, 22 Selbsttestfälle |
| `scripts/pillow_wache.py` | **neu** | Wache P0–P6: Kindprozess-Beweis, Freigabe-Radar (`--online`), Rückbau-Polarität, 31 Selbsttestfälle, Exit 0/1/2 |
| `scripts/tests/test_pillow_sicherheit.py` | **neu** | 61 Verträge: Orakelvergleich, Eichprobe, fail-closed, vergiftete Bäume, Lebenszyklus/Rückbau, Radar mit eingefrorenem Feed, Bestand, CI, Doku |
| `data/pillow_schutz_vertrag.json` | **neu** | Pin, Upstream-Fix, **GHSA-Kennungen**, Härtung, Besitzer, Schließpfad, `haertung_aktiv`, `rueckbau`, Gefahrenklasse |
| 16 Pillow-Nutzer (`scripts/**`) | gehärtet | Härtungsblock vor dem ersten `PIL`-Import |
| `scripts/governance_contract.py` | erweitert | beide Selbsttests im vertraglichen Minimum (C6) |
| `.github/workflows/sicherheits-wache.yml` | erweitert | Job **Pillow-Härtung** (hashgesperrte Installation, Selbsttests, Bestandsmessung, **Freigabe-Radar**, Vertragstests) + Pfadfilter |
| `package.json` | repariert + erweitert | gültiges JSON; `pillow:wache`, `pillow:wache:json`, `pillow:freigabe`, `test:pillow` |
| `package-lock.json` | repariert | derselbe Zusammenschnitt, gleiche Heilung (Lock als Beleg) |
| `SECURITY.md`, `docs/ENTWICKLER-WERKZEUGE.md` | erweitert | Hausregel, Betrieb, Grenzen |
| `CLAUDE.md`, `.claude/skills/ff-pruefen/references/selbsttest-und-wachen.md` | erweitert | D25 (Dauervorgabe: Bibliotheksfehler ohne Freigabe wird im Prozess geheilt) |
| `docs/…`, dieser Bericht | Dokumentation | Wahrheitsort des Vorgangs |

---

## 11 · Bedienung im Betrieb

```bash
npm run pillow:wache         # Härtung, Pin, Vertrag, Eichprobe im Bestand
npm run pillow:wache:json    # maschinenlesbarer Bericht
npm run pillow:freigabe      # + Freigabe-Radar gegen den Advisory-Feed (Netz)
npm run test:pillow          # Selbsttests beider Werkzeuge + 61 Vertragstests
python3 scripts/pillow_haertung.py --probe   # Eichprobe mit und ohne Härtung
```

**Wenn P2 anschlägt:** Härtungsblock vor den ersten `PIL`-Import setzen (beide
Aufrufarten, also mit `if __package__:`). **Wenn P3 anschlägt:** Pin im
Vertrag führen, solange keine Freigabe existiert – oder, sobald
`upstream.fix_in_freigabe` gesetzt ist, `requirements-ci.in` und
`requirements-ci.txt` nachziehen. **Wenn P4 ohne Härtung durchläuft:** nicht
freisprechen, sondern `upstream.fix_in_freigabe` setzen und den Pin nachziehen.
**Wenn P4 mit Härtung scheitert:** die API-Form von `PIL.ImageMath` hat sich
geändert – Härtung anpassen, nicht abschalten. **Wenn P5 anschlägt:** Der
Advisory-Feed meldet eine gepatchte Fassung – Pin mit Hashes nachziehen,
`fix_in_freigabe` an beiden Stellen setzen. **Wenn P6 anschlägt:** Rückbau zu
Ende führen (`haertung_aktiv: false`, `installiere()` entfernen) oder die
Härtung wiederherstellen, wenn die Umgebung noch betroffen ist. Kein Dismiss,
keine Whitelist, kein `# noqa` als Schließpfad.

---

## 12 · Der letzte Meter: warum der Alert offen bleiben muss – und was ihn schließt (26.12.2026, zweite Runde)

Die erste Runde hat die Wirkung beendet. Sie hat **nicht** beantwortet, wodurch
der Alert selbst zugeht. Diese Lücke ist jetzt gemessen und geschlossen.

### 12.1 · Die Fakten des Alerts, nicht die Vermutung darüber

Der Advisory-Feed führt den Fall zweimal, beide unter `pillow`:

| Kennung | CVE | Betroffener Bereich | `first_patched_version` | veröffentlicht |
|---|---|---|---|---|
| `GHSA-rr9w-vmjp-9cg9` | `CVE-2026-137940` | `<= 13.0.0` | **`null`** | 22.12.2026 |
| `GHSA-fmhg-jj2c-g77v` (Dublette) | – | `<= 13.0.0` | **`null`** | 27.11.2026 |

PyPI kennt am 26.12.2026 als jüngste Fassung **13.0.0** (16.10.2026). Damit
gilt: **Es gibt keine Fassung, auf die man ausweichen könnte, und der Feed
nennt keine, die den Fehler behebt.** Dependabot schließt einen Alert, wenn
die ausgelieferte Fassung außerhalb des betroffenen Bereichs liegt – das ist
ohne gepatchte Freigabe unmöglich. Die einzige Alternative wäre eine
**Dismissal**, und die ist hier ausgeschlossen: Sie würde die Messung durch
eine Behauptung ersetzen. Der Alert bleibt also offen, bis Upstream liefert –
**aber niemand muss mehr daran denken.**

### 12.2 · Was den Schließpfad zur Maschine macht

1. **Der Vertrag führt die Kennungen.** `data/pillow_schutz_vertrag.json` →
   `advisories[]` nennt beide GHSA-IDs mit Bereich und `fix_in_freigabe`; die
   Wache validiert das Format (sonst Befund) und verlangt, dass
   `advisories[].fix_in_freigabe` und `upstream.fix_in_freigabe` **übereinstimmen**
   – zwei Quellen in einer Datei dürfen sich nicht widersprechen.
2. **Der Freigabe-Radar (P5) fragt genau diesen Feed.** `--online` holt
   `first_patched_version` je Kennung. Ergebnis heute: `null` → Hinweis,
   Exit 0. Ergebnis ab einer gepatchten Freigabe: **Exit 1** mit vollständiger
   Anweisung (Pin in `.in` **und** `.txt` mit Hashes, beide
   `fix_in_freigabe`, danach Rückbau). Der Radar läuft als eigener Schritt im
   CI-Job `pillow` – mit `GITHUB_TOKEN`, und ein Netzfehler ist **Störung**
   (Exit 2), kein Freibrief (C34). Für Tests und Luftnotbetrieb friert
   `--advisory-datei` eine Antwort ein.
3. **Der Rückbau (P6) ist Pflicht, nicht Kür.** Trägt der Pin den Fix – oder
   läuft die Eichprobe ohne Härtung sauber durch –, ist die Härtung
   überflüssig. Dann verlangt P6 `haertung_aktiv: false`, und P2 dreht die
   Richtung: **kein** Modul darf `installiere()` mehr aufrufen. Eine Brücke
   ohne Rückbau ist eine Dauerlösung, die niemand mehr prüft.

Der Lebenszyklus ist damit in beide Richtungen bewacht:

| `haertung_aktiv` | Messung ohne Härtung | Urteil |
|---|---|---|
| `true` | SIGFPE | ✅ grün – die Brücke trägt (heute) |
| `true` | sauber | ❌ P6 – Rückbau fällig (Vertrag/Freigabe nachziehen) |
| `false` | sauber | ✅ grün – Zielzustand erreicht |
| `false` | SIGFPE | ❌ P6 – Vertrag behauptet Sicherheit, Umgebung ist betroffen |

### 12.3 · Nachweise dieser Runde (gemessen, nicht behauptet)

| Prüfung | Ergebnis |
|---|---|
| `pillow_wache.py --online` gegen den echten Feed | ✅ `advisories: {GHSA-rr9w…: null, GHSA-fmhg…: null}`, Hinweis „keine gepatchte Fassung“, **Exit 0** |
| Radar mit eingefrorenem Fix (`13.1.0`) | ❌ **Exit 1**, P5-FREIGABE mit Nachzieh-Anweisung – die Gegenprobe ist scharf |
| Vertrag temporär `haertung_aktiv: false` | ❌ **Exit 1**: 16 × P6 (Reste in den Modulen) **und** „Umgebung weiter betroffen (Signal 8)“ |
| `npm run pillow:wache` | ✅ 815 Dateien, 0 Funde, 3 Hinweise (Pin betroffen · Radar offline) |
| `pillow_wache.py --selftest` | ✅ **31 Fälle** (neu: Lebenszyklus, Radar ohne/mit Fix, Störung, Vertragspflichtfelder, GHSA-Format, Widerspruch) |
| `python3 -m unittest scripts.tests.test_pillow_sicherheit` | ✅ **61 Tests** (neue Klasse `LebenszyklusTest`) |

### 12.4 · Was bewusst nicht getan wurde

* **Keine Dismissal, keine Whitelist, keine Advisory-Ausnahme.** Der Alert
  bleibt sichtbar; sichtbar offen ist ehrlicher als still geschlossen.
* **Kein eigener Pillow-Build, kein Fork, kein lokales Wheel.** Das würde
  `--require-hashes` (A2) und die Lieferkettenprüfung aushebeln, um ein
  Problem zu lösen, das einen Prozess-Patch nicht braucht.
* **Kein „Härtung bleibt für immer“.** Der Vertrag nennt jetzt die Bedingung
  und die Schritte für den Rückbau; P6 macht sie prüfbar.
* **Keine Änderung an `requirements-ci.*`.** Solange keine gepatchte Fassung
  existiert, wäre jede Versionsänderung eine Behauptung.

### 12.5 · Der Tag, an dem der Alert zugeht

Upstream veröffentlicht eine Fassung mit `f1d7ae1750`; der Feed setzt
`first_patched_version`. Dann, in dieser Reihenfolge: Radar wird rot (P5) →
Dependabot öffnet den Bump-PR → Pin in `.in`/`.txt` mit Hashes, beide
`fix_in_freigabe` auf die Fassung → der Advisory-Audit bestätigt den
Lieferkettenstand → nach dem Merge liegt die ausgelieferte Fassung außerhalb
des betroffenen Bereichs, **Dependabot schließt den Alert selbst** → P6
verlangt den Rückbau, P2 verbietet danach die Härtung. Kein Schritt davon
hängt an einer Erinnerung.

## 13 · Der Rückbau ist vollzogen – belegt, nicht beschlossen (28.12.2026, #1749)

### 13.1 · Woran der Rückbau hing

Nicht an Mut, sondern an einer Messung. Bis zum 28.12. sagte der rote Job
„Pillow-Härtung" nur `Process completed with exit code 2.` – welche der Regeln
P2/P3/P4/P6 griff, stand im flüchtigen Log. Damit war „P6-RUECKBAU ist fällig"
ein Verdacht. Seit `pillow_wache.py --selftest` jeden roten Fall als
`::error::`-Annotation ausgibt, nennt die Wache ihn selbst:

```
Lauf 52279288529 auf 6981692 · ubuntu-24.04 · Python 3.12 · Wheel 13.0.1
Pillow-Wache (Selbsttest)
G6 der echte Bestand ist grün: P6-RUECKBAU data/pillow_schutz_vertrag.json:0 –
Rückbau überfällig: Pin 13.0.1 trägt den Fix ab 13.0.1, die Härtung ist damit
überflüssig – `haertung_aktiv: false` setzen und `installiere()` aus allen
Modulen entfernen
```

Das ist P4 in Reinform: Die Eichprobe läuft **ohne** Härtung sauber. Die
Gegenprobe steht im selben Werkzeug: lokal, mit Pillow 13.0.0, stirbt dieselbe
Probe mit `signal: 8`. Die Wache misst also die Umgebung und wiederholt nicht
den Vertrag.

### 13.2 · Was geändert wurde

* `data/pillow_schutz_vertrag.json`: `haertung_aktiv: false` und ein neuer
  Block `rueckbau_durchgefuehrt` (Datum, Beleg, Umfang, Regel, Ticket). Der
  Vertrag führt den Zustand jetzt, statt ihn zu verbieten.
  **Keine Hash-Änderung, kein Pin-Wechsel, keine Dismissal.**
* 16 Module des Bildpfads: `installiere()` entfernt, an jeder Stelle ein
  Wegweiser-Kommentar – wer den Pin unter die Fix-Fassung senkt, muss die
  Härtung wieder einschalten.
* `scripts/ki_cover_herkunft.py`: `_umgebung()` liest die Pillow-Fassung direkt
  (`PIL.__version__`) statt über `pillow_haertung` – ein Diagnosehelfer ist kein
  Ort, an dem eine zurückgebaute Abhängigkeit überlebt (P6 hätte sie gemeldet).
* `scripts/pillow_wache.py`: `OHNE_HAERTUNGSPFLICHT` enthält zusätzlich
  `scripts/tests/test_pillow_sicherheit.py`. Der Test **der** Brücke ist kein
  Nutzer der Brücke; ohne die Ausnahme meldet P6 ihn als Rest.
* `scripts/tests/test_pillow_sicherheit.py`: zwei Tests waren an den alten
  Zustand gebunden und hätten den Zielzustand dauerhaft verboten – jetzt prüfen
  sie die **Führung** des Zustands:
  `test_jeder_pillow_nutzer_haertet` wertet den Bestand in beiden Richtungen
  (P2 bei `true`, P6 bei `false`), `test_lebenszyklus_ist_verankert` verlangt
  bei `false` Datum, Beleg und einen Pin, der die Freigabe trägt.
* `SECURITY.md`, `docs/ENTWICKLER-WERKZEUGE.md`, Modul-Docstring der Wache:
  der Stand steht dort, wo bisher die Aufforderung stand.

### 13.3 · Was der Rückbau NICHT ist

* **Kein Wegfall der Messung.** `scripts/pillow_haertung.py` bleibt vollständig
  – `--probe`, `--json`, `--selftest` sind der Prüfstand für P4 und werden im
  Vertrag weiter als `haertung` geführt.
* **Kein Freibrief für ältere Umgebungen.** Wer lokal mit 13.0.0 arbeitet,
  sieht jetzt die Wahrheit: `P6-RUECKBAU … die Eichprobe stirbt ohne Härtung
  mit Signal 8 – die Umgebung ist weiter betroffen`. Genau dafür ist
  `pillow_lauffaehigkeit.py` da, und genau deshalb ist die Plattformbindung des
  Pins ein eigener Vorgang (#1794).

### 13.4 · Abnahme

| Prüfung | Ergebnis |
| --- | --- |
| `pillow_wache.py --json` auf dem Zielrunner | grün (P4 sauber, P6 still) |
| `pillow_wache.py --selftest` | grün (G6 „der echte Bestand ist grün") |
| `pillow_haertung.py --selftest` | 22 Fälle grün (unverändert) |
| `test_pillow_sicherheit` | 59 grün, 2 Umgebungsbefunde lokal (13.0.0) |
| Skript-Syntax | 814 Dateien grün |
| Workflow-Vertrag | V1–V7 grün |

**Die Zielkette selbst (nach dem Merge, `main`):**

* `sicherheits-wache.yml`, Pillow-Job auf `61448a0` (Lauf `52306353621`):
  **success, null Annotationen** – P2 prüft jetzt die Abwesenheit, P4 misst
  ohne Härtung sauber, P6 ist still.
* `cover-neu-rendern.yml --pruefen` auf `0bf33b6` (Lauf `52311351868`):
  **success** – der Renderer zeichnet alle 184 Cover ohne Brücke und die
  Pixel stimmen; die Werkbank braucht die Härtung nicht.
* `deploy.yml` auf `1968fef` (Lauf `52312928645`, enthält den Rückbau):
  **success** – inklusive Schritt 36–38 „Cover-Herkunft", Schritt 78
  „KI-Transparenz", `gh-pages`, Pages-Auslieferung und Auslieferungs-Siegel.

Damit ist der Rückbau nicht nur beschlossen, sondern **durch die ganze Kette
gelaufen**.

**Der Rückweg bleibt bewacht:** Senkt jemand den Pin unter 13.0.1, wird P3/P4
rot, und `haertung_aktiv: false` wird zu einem Befund statt zu einer Annahme –
„Vertrag behauptet Sicherheit".
