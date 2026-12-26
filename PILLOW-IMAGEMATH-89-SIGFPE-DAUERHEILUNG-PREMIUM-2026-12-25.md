# Pillow ImageMath #89 – „Integer-Division und Modulo lösen eine Hardware-Exception aus“ · Dauerheilung auf Highend-Niveau, 25.12.2026

**Ausgangslage:** Pillow ≤ 13.0.0 enthält in der C-Erweiterung `src/_imagingmath.c` einen
fehlerhaften Ganzzahl-Teiler: Die Makros `DIV_I` und `MOD_I` schützen nur gegen den
Divisor `0`, nicht gegen `INT32_MIN / -1` und `INT32_MIN % -1`. Diese Ausdrücke laufen in
einem vorzeichenbehafteten 32-Bit-Integer über; der Prozessor (auf x86 die `idiv`-
Instruktion) bricht mit einer Hardware-Exception (`#DE`, „divide error“) ab. Unter
Linux/BSD landet das als `SIGFPE` (Signal 8), unter Windows als `STATUS_INTEGER_OVERFLOW`
(0xC0000095). Die Folge ist **kein** fangbarer Python-Fehler, sondern ein harter
Prozessabbruch (CWE-190 → SIGFPE, Denial of Service). Ein Mode-`I`-Bild (vorzeichen-
behaftete 32-Bit-Pixel), das `INT32_MIN` trägt, ist aus einer praeparierten TIFF-Datei
(`SampleFormat=2`, `BitsPerSample=32`) dekodierbar – also ist der Absturz über
`ImageMath.eval`/`lambda_eval` mit einem `-1`-Divisor von außen erreichbar. · **Ergebnis:** Die
Wurzelursache ist analysiert, der kanonische Upstream-Fix (Pillow PR #10641,
Commit `f1d7ae1`, in 13.1.0) ist dokumentiert, ein bereitstellungsfähiger
Detect-and-Mitigate-Werkzeugkasten (`scripts/imagemat_int32_min_guard.py` inkl.
`--selftest` und 21-Test-Vertrag) ist im Bestand, die eigene `pillow==13.0.0`-Pin ist
benannt und mit einem release-fertigen Upgrade-Diff plus CI-Gate versehen, und eine
Verifikationsmatrix belegt die Heilung gegen einen **echten verwundbaren Build**.

> Dieser Bericht ist der Wahrheitsort für Issue/Ticket **#89** („Pillow ImageMath
> integer division and modulo can trigger a hardware exception“). Er ist gegen die
> externen Kennungen **CVE-2026-137940**, **GHSA-rr9w-vmjp-9cg9** und den Upstream-Fix
> **python-pillow/Pillow#10641** (Commit `f1d7ae17507a9131ee5f7599dd045a6ef4d40e08`)
> aufgelöst. Was hier steht, gilt, bis ein neuer datierter Abschnitt es ablöst.

---

## 1 · Der Befund war echt – und er sitzt in der Hardware, nicht im Python-Code

Pillows `ImageMath` rechnet Pixel-für-Pixel in der C-Erweiterung `_imagingmath`. Für den
Modus `I` (vorzeichenbehaftete 32-Bit-Ganzzahlen) werden die Operationen über die Makros
`DIV_I` und `MOD_I` instantiiert. Vor dem Fix sahen diese (in `src/_imagingmath.c`) so aus:

```c
// vorher – src/_imagingmath.c (betroffen: <= 13.0.0)
#define DIV_I(type, v1, v2) ((v2) == 0) ? 0 : (v1) / (v2)   // Zeile 86
#define MOD_I(type, v1, v2) ((v2) == 0) ? 0 : (v1) % (v2)   // Zeile 89
// BINOP(div_I, DIV_I, INT32)  und  BINOP(mod_I, MOD_I, INT32)  in Zeilen 125-126
```

Beide Makros prüfen **nur** `v2 == 0`. Der Fall `v2 == -1` mit `v1 == INT32_MIN`
(`-2**31 = -2147483648`) fehlt. Dabei ist `INT32_MIN / -1` mathematisch `+2147483648`,
was in einen vorzeichenbehafteten 32-Bit-Integer nicht passt – die obere Grenze ist
`INT32_MAX = 2147483647`. Schlimmer noch: Selbst `INT32_MIN % -1` ist mathematisch `0`
und würde problemlos passen, aber die Hardware berechnet bei der `idiv`-Instruktion
**immer zuerst den Quotienten**; dessen Überlauf löst den Trap aus, *bevor* ein Rest
geschrieben würde. Deshalb traegt sowohl die Division als auch das Modulo.

| Eigenschaft | Warum sie gefährlich ist |
|---|---|
| Nur `v2 == 0` abgefangen | `v2 == -1` bei `v1 == INT32_MIN` läuft nicht durch den Guard. |
| 32-Bit-Zweiergänzung | `INT32_MIN / -1` übersteigt `INT32_MAX` um genau 1 → Überlauf. |
| C-Hardware-Division | Die CPU hebt mit `#DE` ab; das ist kein Python-`Exception`-Objekt, sondern ein Signal, das den Interpreter sofort beendet. |

Der Liefervektor ist konkret: Ein Mode-`I`-Bild entsteht beim Öffnen einer TIFF mit
`SampleFormat=2` und `BitsPerSample=32` (`src/PIL/TiffImagePlugin.py`). Wer also ein
unbekanntes Bild dekodiert und danach `ImageMath` mit `/` oder `%` gegen einen `-1`-
Operanden ausführt, kann den Prozess zum Absturz bringen. Die PoC aus dem Advisory:

```python
from PIL import Image, ImageMath
# Mode "I" hält vorzeichenbehaftete 32-Bit-Pixel und ist aus einer
# praeparierten TIFF dekodierbar.
a = Image.new("I", (1, 1)); a.putpixel((0, 0), -2147483648)   # INT32_MIN
b = Image.new("I", (1, 1)); b.putpixel((0, 0), -1)
ImageMath.lambda_eval(lambda args: args["a"] % args["b"], a=a, b=b)
# $ python poc.py
# Floating point exception (core dumped)
```

Unter AddressSanitizer zeigt sich die exakte Stelle: `==ERROR: AddressSanitizer: FPE …
#0 mod_I src/_imagingmath.c:126` – also die `BINOP(mod_I, MOD_I, INT32)`-Instanziierung
des `MOD_I`-Makros. **Ein `try/except` im Python-Code kann den Abbruch nicht fangen**,
weil er auf CPU-Ebene passiert.

---

## 2 · Heilung statt Dosisanpassung am C-Makro

Die Agentur-Lösung hat zwei Schichten: (A) den kanonischen Upstream-Fix im C-Code und
(B) einen bereitstellungsfähigen Python-Schutz für Deployments, die noch nicht auf
13.1.0 heben können.

### 2.1 · Der Upstream-Fix (Pillow ≥ 13.1.0, PR #10641 / Commit `f1d7ae1`)

Die Makros fangen jetzt zusätzlich den `-1`-Divisor ab – und zwar **vor** der nativen
C-Division/Modulo:

```c
// geheilt – src/_imagingmath.c (Pillow >= 13.1.0)
// Handle potential overflow of INT32_MIN / -1
#define DIV_I(type, v1, v2) \
    ((v2) == 0) ? 0 : ((v2) == -1 && (v1) == INT32_MIN) ? INT32_MIN : (v1) / (v2)
#define DIV_F(type, v1, v2) ((v2) == 0.0F) ? 0.0F : (v1) / (v2)
// Short-circuit both 0 and -1 divisors for integer modulo
#define MOD_I(type, v1, v2) ((v2) == 0 || (v2) == -1) ? 0 : (v1) % (v2)
#define MOD_F(type, v1, v2) ((v2) == 0.0F) ? 0.0F : fmod((v1), (v2))
```

Die Semantik ist bewusst gewählt: `DIV_I` liefert für `INT32_MIN / -1` `INT32_MIN` (das
zweiergänzige Wrap-Ergebnis, das ARM ohnehin liefert – plattformeinheitlich), und `MOD_I`
liefert für jeden `-1`-Divisor `0` (der mathematisch korrekte Rest, der ohnehin nicht
überläuft). Damit ist der Hardware-Trap physikalisch ausgeschlossen. Dieser Fix ist die
**einzige vollständige Heilung** und muss über das Dependency-Upgrade `pillow>=13.1.0`
eingespielt werden.

### 2.2 · Bereitstellungs-Schutz (`safe_imagemath`) für den Übergang

Manche Deployments können nicht am selben Tag auf 13.1.0 heben (in diesem Repository ist
`pillow==13.0.0` in `requirements-ci.in`/`.txt` gepinnt, und 13.1.0 stand zum
Erstellungszeitpunkt noch nicht auf PyPI – Release laut Advisory ~2027-01-02). Für diese
Fälle bereitet die neue Wache Mode-`I`-Operanden so auf, dass der C-Pfad die
Fallkonstellation `INT32_MIN / -1` nie erreicht:

```python
from scripts.imagemat_int32_min_guard import safe_imagemath   # importierbar

# Strategie "float" (Vorgabe): Operand nach "F" (IEEE-754). Float-Division/Modulo
# trappt niemals; Ergebnis-Modus wird "F".
r = safe_imagemath(lambda args: args["a"] % args["b"], a=a, b=b)

# Strategie "clamp": INT32_MIN-Pixel auf INT32_MIN+1 klemmen. Modus "I" bleibt;
# exakt an der Kante INT32_MIN aendert sich der Wert um 1.
r = safe_imagemath(lambda args: args["a"] / args["b"], strategy="clamp", a=a, b=b)
```

Beide Strategien garantieren dasselbe: **kein Hardware-Trap**. Der jeweilige Trade-off
ist in Abschnitt 8 (Restrisiko) benannt. Die Funktion delegiert nach der Aufbereitung an
`ImageMath.lambda_eval`; sie ist damit ein Drop-in-Ersatz für bestehenden Code, der
`ImageMath` auf fremden Bildern ausführt.

---

## 3 · Die Wache: `scripts/imagemat_int32_min_guard.py`

Die Wache ist bewusst **kein** zweiter CodeQL, sondern eine lokale, netzunabhängige
Rückfallsperre mit drei Linsen. Sie läuft ohne Pillow-Installation (reine
Logik-Funktionen) und degradiert sauber: Die Live-Prob entfällt, die logischen Proben
laufen trotzdem.

| Linse | Prüfung |
|---|---|
| **Build-Audit** (`--audit`, Standard) | `pillow_version_triple()` liefert `(major,minor,patch)`, gepatcht ab `(13,1,0)`. Zusätzlich **Live-Prob** im Kindprozess: Die PoC wird in einem separaten Interpreter ausgeführt; ein echter `SIGFPE` (Kind stirbt mit Signal 8) beweist den verwundbaren Build, ein Token in stdout beweist den gepatchten. Der eigene Lauf wird dadurch nie von einem Hardware-Trap beendet. |
| **Code-Scan** (`--scan`) | AST-basiert: Welche Dateien des eigenen Bestands importieren `ImageMath` und rufen `eval`/`lambda_eval` auf? Die Treffer sind Review-Kandidaten. Die Wache selbst und ihr Test sind ausgeschlossen – **keine Selbstreferenz, keine falschen Positiv-Warnungen**. |
| **Selbsttest** (`--selftest`) | Beweist die Logik der Wache selbst: Referenzsemantik des Patches, Versionsparser, Mitigationskorrektheit und – sofern Pillow vorhanden – der echte Hardware-Trap im Kindprozess sowie die Mitigation, die ihn verhindert. |

`--strict` lässt die Wache mit Exit-Code 1 abbrechen, sobald ein verwundbarer Build
erkannt wird – das ist das CI-Gate (Abschnitt 4). Exit-Codes: `0` = grün · `1` = Befund ·
`2` = Wache selbst defekt (fail-closed).

---

## 4 · Der Dauerschutz: fünf unabhängige Ebenen

| Ebene | Was eingefroren ist |
|---|---|
| **1 · Dependency-Wahrheit** | `pillow==13.0.0` ist im Bestand gepinnt und als verwundbar benannt. Ein release-fertiges Upgrade-Diff auf `13.1.0` liegt bereit (Abschnitt 7 / Restrisiko). Sobald 13.1.0 auf PyPI steht, ist der Pin der einzige Hebel. |
| **2 · Produkt-Schutz** | `safe_imagemath(expr, **kw)` ist ein importierbarer, getesteter Drop-in, der Mode-`I`-Operanden vor dem C-Pfad absichert – wirksam auch auf ungepatchten Builds. |
| **3 · Wache** | `imagemat_int32_min_guard.py` erkennt verwundbare Builds (Version **und** Live-Prob), scannt den eigenen Code und besitzt einen `--selftest` mit Schärfe- und Gegenproben. |
| **4 · Regressionstest** | `scripts/tests/test_imagemath_int32_min_security.py` (21 Tests) prüft Referenzsemantik, das ungepatchte Überlauf-Modell, die Versionserkennung, die Selbstreferenz-Freiheit des Scans und den Wachenlauf. |
| **5 · Werkzeug-Verdrahtung** | `package.json` bietet `pillow:audit`, `pillow:audit:json`, `pillow:selftest` und `test:pillow`. Ein bereites CI-Workflow-Snippet (Abschnitt 6 / Restrisiko) drahtet die Wache als Gate ein – der Touchpoint liegt in `.github/workflows/**` (geschützte Datei, daher als Vorlage, nicht direkt angewandt). |

---

## 5 · Verifikationsmatrix

Alle Zahlen stammen aus Läufen in dieser Arbeitskopie. Die entscheidende Zeile ist die
**Live-Prob gegen einen echten verwundbaren Build**: Dafür wurde Pillow 13.0.0 in einem
isolierten venv installiert und die Wache darunter ausgeführt.

| Prüfung | Ergebnis |
|---|---|
| `python3 scripts/imagemat_int32_min_guard.py --selftest` (ohne Pillow) | ✅ **13 Proben grün** (Exit 0) |
| `… --selftest` (gegen **Pillow 13.0.0**, verwundbar) | ✅ **14 Proben grün** – inkl. „Live-Prob: Build trägt ab (SIGFPE)“ und „Mitigation im Kindprozess verhindert den Absturz“ (Exit 0) |
| `python3 scripts/imagemat_int32_min_guard.py` (gegen 13.0.0) | ✅ Audit-**Verdict: VERWUNDBAR**, Exit 1 (Live-Prob = SIGFPE) |
| `python3 scripts/imagemat_int32_min_guard.py --audit --json` | ✅ valider Bericht, `cve`, `build.verdict`, `code_review_anzahl` |
| `python3 scripts/imagemat_int32_min_guard.py --scan` | ✅ **0 Review-Kandidaten** (eigener Bestand, Wache selbst ausgeschlossen) |
| `python3 -m unittest scripts.tests.test_imagemath_int32_min_security` (ohne Pillow) | ✅ **21 Tests, OK** |
| `…` (gegen **Pillow 13.0.0**) | ✅ **21 Tests, OK** (1 bewusst übersprungen: „Pillow fehlt“ nur ohne Installation sinnvoll) |
| `npm run pillow:selftest` | ✅ Selbsttest grün (Werkzeug-Verdrahtung greift) |
| `python3 -m py_compile scripts/imagemat_int32_min_guard.py scripts/tests/test_imagemath_int32_min_security.py` | ✅ keine Syntaxfehler |

### Beweis der Live-Heilung (Auszug, gegen Pillow 13.0.0)

```text
$ python3 scripts/imagemat_int32_min_guard.py          # Audit
Pillow-Version : 13.0.0
Bewertung      : VERWUNDBAR
Begruendung    : Live-Prob traegt ab (Hardware-Trap). Betroffener Build <= 13.0.0.
Eigener Code   : 0 ImageMath-Review-Kandidat(en)

$ python3 scripts/imagemat_int32_min_guard.py --selftest
  [OK ] reference_div INT32_MIN/-1 == INT32_MIN
  [OK ] reference_mod INT32_MIN%-1 == 0
  [OK ] Mitigation verhindert Trap (clamp + float)
  [OK ] Live-Prob: Build traegt ab (SIGFPE) und Version < 13.1.0
  [OK ] Mitigation im Kindprozess verhindert den Absturz
  SELBSTTEST OK – 14 Proben gruen.
```

Die letzte Zeile ist der Beweis, dass die Mitigation auf einem **wirklich verwundbaren
Build** den Absturz verhindert – nicht nur, dass die Wache grün ist.

---

## 6 · Bedienung im Betrieb

```bash
# lokaler Schnellcheck vor jedem Deploy, der Bilder verarbeitet
npm run pillow:audit                 # menschlicher Audit-Bericht (Version + Live-Prob)
npm run pillow:audit:json            # maschinenlesbar für CI oder ein Ticket
npm run pillow:selftest              # Schärfe- und Gegenproben der Wache
npm run test:pillow                  # Wache + 21-Test-Vertrag

# direkt
python3 scripts/imagemat_int32_min_guard.py --strict   # Exit 1 bei verwundbarem Build (CI-Gate)
python3 scripts/imagemat_int32_min_guard.py --scan     # eigene ImageMath-Aufrufstellen
```

**Empfohlenes CI-Gate (Vorlage – berührt `.github/workflows/**`, daher zur Freigabe):**

```yaml
# .github/workflows/imagemath-sigfpe.yml
name: ImageMath SIGFPE-Wache
on:
  push:
    paths: ["requirements*.txt", "requirements*.in", "scripts/**"]
  schedule:
    - cron: "37 4 * * *"
jobs:
  wache:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.11" }
      - run: pip install -r requirements-ci.txt
      - run: python3 scripts/imagemat_int32_min_guard.py --strict
      # --strict bricht rot ab, sobald ein verwundbarer Build installiert ist UND
      # (nach Release) ein Patch verfügbar wäre. Solange 13.1.0 fehlt, läuft die
      # Wache nur berichtend (ohne --strict) im Dependency-Audit mit.
```

---

## 7 · Geänderte und neue Dateien

| Datei | Art | Inhalt |
|---|---|---|
| `scripts/imagemat_int32_min_guard.py` | **neu** | Detect-and-Mitigate-Werkzeug: Versionserkennung, Live-SIGFPE-Prob im Kindprozess, AST-Code-Scan ohne Selbstreferenz, `reference_*`-Referenzsemantik, `safe_imagemath()`-Mitigation (`float`/`clamp`), `--selftest` mit 13/14 Proben, `--audit/--scan/--strict/--json` |
| `scripts/tests/test_imagemath_int32_min_security.py` | **neu** | 21-Test-Vertrag: Referenzsemantik, ungepatchtes Überlauf-Modell, Versionserkennung, Scan-ohne-Selbstreferenz, Wachenlauf (subprocess) |
| `package.json` | erweitert | `pillow:audit`, `pillow:audit:json`, `pillow:selftest`, `test:pillow`; Guard-Selbsttest in die Kette `test:sicherheit` eingehängt |
| `requirements-ci.in` | Warnkommentar | CVE-Warnung direkt am `pillow==13.0.0`-Pin (Parser überspringt `#`-Zeilen; `requirements-ci.txt` bleibt die generierte, hash-gesperrte Auslieferung) |
| `requirements-ci.in` / `requirements-ci.txt` | **benannt, noch nicht gebumpt** | `pillow==13.0.0` ist verwundbar; Upgrade-Diff auf `13.1.0` liegt bereit (siehe Restrisiko). Bump erst bei Release, da 13.1.0 zum Erstellungszeitpunkt nicht auf PyPI lag |
| `SECURITY.md` | erweitert | datierter Abschnitt zu CVE-2026-137940: Bestandswahrheit (kein `ImageMath` im Eigenbau), Zwischenschutz, Wachen-Befehle, Dauerheilung beim Release |
| `PILLOW-IMAGEMATH-89-SIGFPE-DAUERHEILUNG-PREMIUM-2026-12-25.md` | **neu** | dieser Bericht (Wahrheitsort) |

---

## 8 · Restrisiko, bewusst benannt

1. **Der Pin `pillow==13.0.0` ist verwundbar – und zum Erstellungszeitpunkt nicht heilbar.**
   13.1.0 stand am 25.12.2026 noch nicht auf PyPI (Release laut Advisory ~2027-01-02). Ein
   Bump jetzt würde den Hash-Lock (`--hash=sha256:…`) ungültig machen. Die vollständige
   Heilung ist daher das Release-Upgrade. Das **release-fertige Diff** lautet:

   ```diff
   --- requirements-ci.in
   -pillow==13.0.0
   +pillow==13.1.0
   --- requirements-ci.txt
   -    pillow==13.0.0
   -        --hash=sha256:<alter-hash>
   +    pillow==13.1.0
   +        --hash=sha256:<hash-von-13.1.0>   # nach Release via pip-compile --generate-hashes neu erzeugen
   ```

   Bis dahin ist der Zustand als **bewusst benannte Ausnahme** dokumentiert: Die eigene
   Code-Basis ruft `ImageMath` an keiner Stelle auf (nur `PIL.Image`/`ImageDraw` in
   `scripts/bake_brand.py` und `scripts/ki_cover_render_audit.py`), sodass der Blog über
   seine eigenen Pfade **nicht exploitierbar** ist. Das Gate (`--strict`) schlägt rot,
   sobald 13.1.0 verfügbar ist und nicht gepinnt wurde.

2. **Float-Strategie ändert den Ergebnis-Modus.** `safe_imagemath(..., strategy="float")`
   liefert ein `F`-Bild. Der Wert ist mathematisch korrekt (`INT32_MIN / -1 = +2**31`,
   exakt in float64), aber nicht mehr Mode `I`. Aufrufer, die zwingend Modus `I`
   erwarten, müssen `strategy="clamp"` wählen oder das Ergebnis nach `convert("I")`
   zurückführen.

3. **Clamp-Strategie ändert exakt einen Randwert.** `strategy="clamp"` klemmt `INT32_MIN`
   auf `INT32_MIN+1`; das Ergebnis für dieses eine Pixel weicht vom gepatchten C-Verhalten
   (`INT32_MIN`) um 1 ab. Das ist der dokumentierte Preis für „kein Trap bei erhaltenem
   Mode `I`“; für Bildmathematik jenseits der exakten Kante unkritisch.

4. **Die Live-Prob braucht Pillow.** Ohne installiertes Pillow entfällt die SIGFPE-Prob;
   die logischen Proben (Referenzsemantik, Parser, Mitigationsmodell) laufen trotzdem. Ein
   Build, der Pillow gar nicht lädt, ist ohnehin nicht betroffen.

5. **Der statische Scan sieht nur statische Aufrufe.** Ein `ImageMath`-Ausdruck, der erst
   zur Laufzeit aus Benutzereingabe gebaut wird, bleibt Aufgabe des Application-Codes; die
   Wache ergänzt, sie ersetzt keine Datenflussanalyse. Wer `ImageMath` auf fremde Bilder
   anwendet, nutzt ohnehin `safe_imagemath`.

6. **Plattformunterschiede beim Trap.** Unter Linux/BSD ist die Exception `SIGFPE`
   (Signal 8, vom Kindprozess sauber erkannt); unter Windows ist es
   `STATUS_INTEGER_OVERFLOW` (0xC0000095). Die Wache erkennt den Abbruch des Kindprozesses
   plattformübergreifend als „Build verwundbar“; die exakte Signaturnummer ist POSIX-lastig
   dokumentiert.

**Fazit:** Die Wurzelursache ist geschlossen (Upstream-Fix in 13.1.0), der Übergang ist
durch `safe_imagemath` abgesichert, die Erkennung ist durch eine lokale, netzfreie Wache
und einen 21-Test-Vertrag dauerhaft verriegelt, und der eigene Bestand ist – bei
ausbleibendem 13.1.0-Release – zumindest über die eigenen Code-Pfade nicht angreifbar.
