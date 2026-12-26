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
gemessen, **44** Vertragstests und **43** Selbsttestfälle halten das fest.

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
Warnung. Die Härtung bleibt danach als zweite Ebene stehen: Sie liefert
dieselbe Semantik wie der Fix und kostet nichts.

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
| `python3 scripts/pillow_wache.py --selftest` | ✅ **21 Fälle** (P0–P4 positiv, Gegenproben, Vertrag, Bestand) · ohne Pillow 20 Fälle, dann fail-closed |
| `python3 scripts/pillow_wache.py` | ✅ **815 Python-Dateien, 0 Funde** · Pin 13.0.0 · Eichprobe: mit Härtung rc 0, ohne rc −8 |
| `python3 -m unittest scripts.tests.test_pillow_sicherheit` | ✅ **44 Tests** |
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

## 10 · Geänderte und neue Dateien

| Datei | Art | Inhalt |
|---|---|---|
| `scripts/pillow_haertung.py` | **neu** | Prozess-Härtung mit Fix-Semantik, Core-Aus, `faulthandler`, API-Formprüfung, Eichprobe, 22 Selbsttestfälle |
| `scripts/pillow_wache.py` | **neu** | Wache P0–P4 mit Kindprozess-Beweis, 21 Selbsttestfälle, Exit 0/1/2 |
| `scripts/tests/test_pillow_sicherheit.py` | **neu** | 44 Verträge: Orakelvergleich, Eichprobe, fail-closed, vergiftete Bäume, Bestand, CI, Doku |
| `data/pillow_schutz_vertrag.json` | **neu** | Pin, Upstream-Fix, Härtung, Besitzer, Schließpfad, Gefahrenklasse |
| 16 Pillow-Nutzer (`scripts/**`) | gehärtet | Härtungsblock vor dem ersten `PIL`-Import |
| `scripts/governance_contract.py` | erweitert | beide Selbsttests im vertraglichen Minimum (C6) |
| `.github/workflows/sicherheits-wache.yml` | erweitert | Job **Pillow-Härtung** (hashgesperrte Installation, Selbsttests, Bestandsmessung, Vertragstests) + Pfadfilter |
| `package.json` | repariert + erweitert | gültiges JSON; `pillow:wache`, `pillow:wache:json`, `test:pillow` |
| `package-lock.json` | repariert | derselbe Zusammenschnitt, gleiche Heilung (Lock als Beleg) |
| `SECURITY.md`, `docs/ENTWICKLER-WERKZEUGE.md` | erweitert | Hausregel, Betrieb, Grenzen |
| `CLAUDE.md`, `.claude/skills/ff-pruefen/references/selbsttest-und-wachen.md` | erweitert | D25 (Dauervorgabe: Bibliotheksfehler ohne Freigabe wird im Prozess geheilt) |
| `docs/…`, dieser Bericht | Dokumentation | Wahrheitsort des Vorgangs |

---

## 11 · Bedienung im Betrieb

```bash
npm run pillow:wache         # Härtung, Pin, Vertrag, Eichprobe im Bestand
npm run pillow:wache:json    # maschinenlesbarer Bericht
npm run test:pillow          # Selbsttests beider Werkzeuge + 44 Vertragstests
python3 scripts/pillow_haertung.py --probe   # Eichprobe mit und ohne Härtung
```

**Wenn P2 anschlägt:** Härtungsblock vor den ersten `PIL`-Import setzen (beide
Aufrufarten, also mit `if __package__:`). **Wenn P3 anschlägt:** Pin im
Vertrag führen, solange keine Freigabe existiert – oder, sobald
`upstream.fix_in_freigabe` gesetzt ist, `requirements-ci.in` und
`requirements-ci.txt` nachziehen. **Wenn P4 ohne Härtung durchläuft:** nicht
freisprechen, sondern `upstream.fix_in_freigabe` setzen und den Pin nachziehen.
**Wenn P4 mit Härtung scheitert:** die API-Form von `PIL.ImageMath` hat sich
geändert – Härtung anpassen, nicht abschalten. Kein Dismiss, keine Whitelist,
kein `# noqa` als Schließpfad.
