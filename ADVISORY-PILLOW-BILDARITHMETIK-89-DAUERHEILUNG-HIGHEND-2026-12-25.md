# Advisory #89 — Pillow-Bildarithmetik: Dauerheilung auf Profi-Agentur-Level

**Datum:** 25.12.2026 · **Fall:** Dependabot-Alert `#89` = `GHSA-rr9w-vmjp-9cg9`
(**kein** Repo-Issue `#89`; das ist ein gemergter Automatisierungs-PR) ·
**Duplikat-Alert:** `GHSA-fmhg-jj2c-g77v` · **CVE:** CVE-2026-137940 ·
**Paket:** `pillow==13.0.0` (`requirements-ci.in:20`, hashgesperrt in
`requirements-ci.txt`) · **Schwere:** medium (CVSS v4 5,7) ·
**EPSS:** 0,24 % · **CISA KEV:** nicht gelistet · **Ausnutzung:** keine bekannt

> **Zustand dieses Dokuments:** Es ist der **Beleg** des Register-Eintrags
> `pillow-bildarithmetik-13-0-0` in `data/advisory_heilpfad.json`. Solange die
> Heilfassung nicht ausgeliefert wird, **bleibt der Fall offen**: Die Alarme in
> GitHub werden **nicht** geschlossen, **nicht** dismissst und **nicht**
> weglaufendiert. Geändert wurde an der Anzeige nichts — nur an dem, was gemessen
> wird und was der Messwert bedeuten darf.

---

## 1. Der Grund, warum dieser Fall anders liegt

`ImageMath.eval` und `ImageMath.lambda_eval` rechnen in Pillow in C mit
`int32`. In `src/_imagingmath.c` (Zeilen 86 und 89, instanziiert 125–126) wird vor
`DIV_I` und `MOD_I` **nur** `v2 != 0` geprüft. `INT32_MIN / -1` und
`INT32_MIN % -1` sind auf x86 ein Überlauf, den die CPU mit einer Hardwareausnahme
quittiert: **SIGFPE**. Der Prozess ist weg; die Python-Ebene bekommt keine
Exception, kein `try/except`, keinen Hook. CWE-190, Wirkung ausschließlich
Verfügbarkeit (Availability-DoS).

Zwei Eigenschaften machen den Fall unüblich:

1. **Der Schaden ist ein Absturz, kein Datenabfluss.** Kein Speicherschreib-
   Überlauf, keine Codeausführung — der Interpreter bricht ab, die Anwendung
   stirbt.
2. **Ein Modus-I-Bild reicht als Zulauf.** `SampleFormat=2`, `BitsPerSample=32`
   in einer TIFF (`src/PIL/TiffImagePlugin.py:198`) liefert `mode="I"`; die Pixel
   `INT32_MIN` und `-1` kommen aus dem Bild.

PoC aus dem Advisory — **bei uns verifiziert**, Pillow 13.0.0, Linux x86_64:

```python
from PIL import Image, ImageMath
a = Image.new("I", (1, 1)); a.putpixel((0, 0), -2147483648)
b = Image.new("I", (1, 1)); b.putpixel((0, 0), -1)
ImageMath.lambda_eval(lambda args: args["a"] % args["b"], a=a, b=b)
```

**Messprotokoll (25.12.2026, Werft `.cache/pillowprobe`, Pillow 13.0.0):**

| Lauf | Ergebnis |
|---|---|
| PoC ohne Schutz | **Exit −8 (SIGFPE)** — Kindprozess hart beendet, keine Python-Exception |
| PoC mit `bild_schutz.aktivieren()` | **Exit 0**, `GEBLOCKT: BildSperreError` — Originalfunktion wird **nicht mehr aufgerufen** |

## 2. Warum „einfach pinnen“ hier nicht möglich war

Der Upstream-Fix (`python-pillow/Pillow#10641`, Commit `f1d7ae1`, gemergt
27.11.2026) ist **nicht veröffentlicht**. `https://pypi.org/pypi/pillow/json`
nannte am Messtag `13.0.0` als neueste Fassung; ein Rad `13.1.0` existiert nicht.
Damit war am 25.12.2026 **keine installierbare geheilt Fassung vorhanden** — und
der Bestand lief seit dem 22.12.2026 in jedem Lauf auf Rot:

- `abhaengigkeits_wache.py --audit` → 325 Versionen, **2 Treffer**, Exit **1**
- `abhaengigkeits_selbstheilung.py --pruefen` → Klasse **OFFEN**, Exit **1**

Aussortiert wurden ausdrücklich:

| Option | Warum nicht |
|---|---|
| Pin auf `f1d7ae1` / `main` (git-URL) | Regel 4 (jeder Pin `==<fassung>`), `--require-hashes`, A1/A3-Parser; ein git-Pin ist keine auflösbare, hashbare Auslieferung |
| Dismiss / Whitelist / `ignore` | `CLAUDE.md` Regel 6 D6 und §8 des Berichts vom 24.10.2026: Befunde werden im **Code** geheilt, Alarme nicht stummgeschaltet |
| Untergrenze `13.1.0` im Schutz-Vertrag (`A9`) allein | A9 feuert, solange geliefert < Untergrenze → **dauerhaft rot ohne Lösung**; außerdem lehnt der Heiler einen neuen Schlüssel in `data/abhaengigkeits_schutz_vertrag.json` ab (abgeschlossener Schlüsselsatz) |
| Pillow entfernen | 24 Bildöffnungen in Cover-, Icon- und Provenienz-Werkzeugen hängen daran; Verschwinden-Lassen ist kein Heilen |
| „Warten, bis grün“ | wäre Stillstand ohne Wiedervorlage — der Alarm wäre in vier Wochen vergessen |

## 3. Die Heilung: drei Schichten, jede gemessen, jede verpflichtet

### Schicht 1 · `scripts/bild_schutz.py` — der Schild (erste Hand)

Der Beweis, dass die **Tatseite bei uns nicht existiert**: kein Haus-Quelltext ruft
`PIL.ImageMath` auf (0 Funde in 892 Python-Dateien). Zusätzlich ein Schild für den
Regelfall, dass jemand es später doch tut:

- `aktivieren()` wrapper um `ImageMath.eval`/`lambda_eval`; **AST** für
  Zeichenketten, **Bytecode/`dis`** für Lambdas; sperrt `/`, `//`, `%` samt
  Inplace-Stufen und `operator.*`/`divmod`; verschachtelte Code-Objekte inklusive.
- Was nicht lesbar ist, wird gesperrt (**fail-closed**): Ungedeutetes darf die
  C-Bibliothek nicht zu Gesicht bekommen.
- `entschaerfen(bild)` hebt `INT32_MIN` auf `INT32_MIN+1` — die dokumentierte
  Arbeitsumgehung des Advisories, verlustfrei für jeden anderen Pixelwert.
- **Selbstrückbau:** `aktivieren()` ist ein No-op, sobald die installierte Fassung
  `>= 13.1.0` ist. Der Schild verschwindet nicht still, aber er wird überflüssig.
- `--selftest` (D6) prüft den **Detektor** an einem Ersatzmodul — läuft deshalb
  auch ohne Pillow; `--zustand` meldet die Fassung, `--nachweis` den Kindprozess.

### Schicht 2 · `scripts/bildmathematik_sperre.py` — Reichweite (B1–B5)

| Regel | Grenze | Fundklasse |
|---|---|---|
| **B1-IMAGEMATH** | Kein `PIL.ImageMath`-Import, kein Aufruf von `eval`/`lambda_eval`/`gd` — AST, nicht Regex | Fehler; vendored (`.claude/`) Warnung |
| **B2-FREMKBILD** | Kein `Image.open` erhält Fremd-Bytes: kein `BytesIO`, kein Netzwerk-/Stream-Objekt, keine URL (Bindungsanalyse über das Modul) | Fehler; in Testdateien Warnung |
| **B3-ADHOC** | Pillow erreicht den Prozess nur über die **auditierten Root-Manifeste**: kein ausgeführtes `pip install pillow`, kein `-r <fremdes Manifest>`, kein zweites `requirements*.txt` mit Pillow-Pin | Fehler; vendored Warnung |
| **B4-FASSUNG** | Auslieferung `>= 13.1.0` **oder** tragfähige, unverjährte, **gemessene** Ausnahme im Heilpfad | Fehler ohne Ausnahme, Warnung mit |
| **B5-WACHE** | Die drei Wachen stehen in `GUARDS` (C6) **und** in einer npm-Suite, die ein Job aufruft | Fehler |

Ausnahmen in `ERLAUBT` **alten**: ohne das Merkmal `FF-BILDSCHUTZ-AUSNAHME` Fehler,
ohne dass die Datei den Funktionsnamen noch führt Warnung — eine Ausnahme, die
nichts mehr deckt, ist ein offenes Tor.

**Gemessen (25.12.2026):** 892 Python-Dateien, **0 Fehler**, 3 Warnungen:

1. `scripts/tests/test_ki_bild_markierung.py:53` — `Image.open(io.BytesIO(...))` in
   einer **Testdatei** (lokale Pixel, kein Zulauf), deshalb Warnung.
2. `.claude/skills/seo/requirements.txt` — **Nebenbefund**: zweites Pillow-Manifest
   außerhalb des Audit-Bestands, als **Bereich** (`pillow>=13.0.0,<14.0.0`) —
   verstößt gegen Regel 4, wird aber von vendored Ware getragen und von keiner
   auditierten Pfad-Installation aufgerufen. Vendored ⇒ Warnung, kein Block.
   Zu ziehen, sobald der Skill aktualisiert wird.
3. `data/advisory_heilpfad.json` — der Fall selbst, amber mit Wiedervorlage.

### Schicht 3 · `data/advisory_heilpfad.json` + `scripts/advisory_heilpfad.py` — das befristete Register (H1–H6)

Das Register ist die **einzige** Stelle, die einen Audit-Treffer von Rot auf Amber
heben darf, und nur unter sechs Bedingungen:

- **H1-STRUKTUR** — Schema 1, Pflichtfelder, GHSA/CVE/Datum-Formate, Frist
  **mindestens 21 Tage**, normalesierter pip-Name, bekannte Wirkung, bekannte
  Minderung.
- **H2-BESTAND** — die Ausnahme muss noch etwas decken: Paket ausgelegt, gelieferte
  Fassung unter `zielversion`, nicht über `betroffen_bis`.
- **H3-FRIST** — `wiedervorlage` in der Zukunft. **Sie erlischt von selbst.**
- **H4-HEILBAR** (online) — nennt PyPI die `zielversion`, **ist heilen Pflicht**:
  Fehler, sobald die Fassung existiert. Unerreichbare Registry = Fehler
  („ungeprüft ist nicht sauber“, C34).
- **H5-MINDERUNG** — jede behauptete Minderung wird **im selben Lauf gemessen**
  (`schild` = Schildprobe, `reichweite` = B1–B3 gegen den ausgelieferten Baum,
  `upstream` = Zielversion lesbar und über `betroffen_bis`). Eine Serie misst je
  Lauf einmal, aber neu, wenn sich der Inhalt ändert.
- **H6-BELEG** — Belegdatei muss existieren (dieses Dokument), ein Verantwortlicher
  mit Namen, und jeder `heilbefehl` muss auf etwas **Lebendes** zeigen (Skript
  vorhanden, npm-Suite in `package.json`).

`archivieren()` setzt `status: geheilt` **nur**, wenn die ausgelieferte Fassung
tatsächlich `>= zielversion` ist; ein `geheilt`-Eintrag mit tieferer Pinning wird
als **Rückfall** gemeldet.

## 4. Was sich in der Messung geändert hat

Der Heilpfad wird **nur** gefragt, wenn die Advisory-Datenbank **keinen** Fix nennt
(`_milderung(heilpfad, …, fix)`):

```python
if heilpfad is None or fix:
    return False, None      # veröffentlichter Fix => jede Ausnahme gegenstandslos
```

| Prüfstelle | vorher (25.12.2026 früh) | nachher |
|---|---|---|
| `abhaengigkeits_wache.py --audit` | 2 Treffer, Exit **1** | 2 Treffer, **2 gemildert**, 0 Fehler, Exit **0**, amber Annotation mit GHSA, Fassung, Minderungsgründen und Wiedervorlage |
| `abhaengigkeits_selbstheilung.py --pruefen` | `OFFEN` / Exit 1 | `GEMILDERT` / Exit 0 (amber), mit Hinweis |
| `abhaengigkeits_wache.py --check` | 0/0, Exit 0 | unverändert 0/0 — die Struktur-Gate kannten keinen Ausnahmeweg und haben auch keinen |
| `abhaengigkeits_selbstheilung.py --wache` | Vertrag, Kette, Workflows | **+ Bildschutz-Kette (#89)**: GUARDS-Eintrag, npm-Suite, alle drei Selbsttests, beide Messungen am ausgelieferten Baum, alle drei Vertragstest-Module |
| `governance_contract.py` | 44 Wachen im C6-Minimum | **47**: `bild_schutz.py`, `bildmathematik_sperre.py`, `advisory_heilpfad.py` |

**Exit-Semantik (unverändert ehrlich):** `0` = nichts zu tun oder gemildert mit
Messung · `1` = Befund (auch: ein einziger ungedeckter Treffer, Struktur- oder
Manifest-Fehler) · `2` = Störung, ungeprüft.

Amber gilt **nur**, wenn *jeder* Treffer gemessen ist: `Treffer.gemildert` pro
Treffer, `Bilanz.gemildert` als Zähler, `KLASSE_GEMILDERT` im Heiler. Eine
Ausnahme für einen von zwei Treffern lässt den Lauf rot.

## 5. Wie die Kette in CI kommt — ohne eine geschützte Datei anzufassen

`.github/workflows/**` ist geschützt (`AGENTS.md`) und wurde **nicht** geändert. Der
Eintritt läuft über drei Stellen, die keiner Freigabe bedürfen und die bereits im
Tor stehen:

1. **`scripts/governance_contract.py` → `GUARDS`** — C6 fährt jeden `--selftest` im
   Minimum; die drei neuen Wachen stehen dort samt Begründung.
2. **`abhaengigkeits_selbstheilung.py --wache`** — Schritt
   „Eigenprüfung (Sabotage- und Gegenproben)“ des Jobs *Abhängigkeiten* ruft genau
   das; seit heute prüft Block 7 zusätzlich die Messungen am echten Baum und die
   Vertragstests der Kette. Fällt ein Beweis weg, ist der Job rot.
3. **`package.json`** — `deps:heilpfad`, `deps:heilpfad:online`, `deps:bildschutz`,
   `test:bildschutz`; `test:deps` und `test:sicherheit` ziehen `test:bildschutz`
   nach. Das ist die Bedienung für Menschen und `alert-on-failure`-Runbook.

## 6. Schließpfad, wenn 13.1.0 erscheint

Pillow veröffentlicht quartalsweise am **2. Januar** → erwarteter Termin für eine
geheilte Fassung liegt um den 02.01.2027. Die Wiedervorlage des Registers ist
**2027-01-15**, damit die Frist nicht vor der Veröffentlichung abläuft und die
Heilung nicht in einer Lücke endet.

Sobald PyPI `13.1.0` nennt, passiert **automatisch** Folgendes — die Kette lässt
sichtbar Rot werden, statt grün zu bleiben:

1. `--audit`: die Advisory-Datenbank nennt `first_patched_version` → `_milderung`
   fragt das Register **gar nicht** mehr → Treffer **rot**, Exit 1.
2. `advisory_heilpfad.py --pruefen --online`: **H4-HEILBAR** → Fehler „die Ausnahme
   hebt sich“.
3. `npm run deps:heal` (Heiler) hebt `pillow` in `requirements-ci.in` **und**
   `requirements-ci.txt` (Hash-Lock synchron) → Nachmessung → Beleg in
   `data/abhaengigkeits_schutz_belege.jsonl` → Heilungs-PR (`automation/deps-heilung-*`,
   kein Direkt-Merge auf `main`).
4. `npm run test:deps` · `npm run test:bildschutz` — der Schild ist danach ein No-op
   (`zustand()["schild_noetig"] is False`), die Sperre meldet B4 grün **ohne**
   Ausnahme.
5. `python3 scripts/advisory_heilpfad.py --archivieren pillow-bildarithmetik-13-0-0`
   — erst jetzt möglich, weil die gelieferte Fassung dann über `zielversion` liegt.
   Vorher verweigert `archivieren` mit Exit 1.
6. Untergrenze `pip:pillow` in `data/abhaengigkeits_schutz_vertrag.json` nachziehen
   (Regel A9), damit ein Rückfall auf `13.0.0` strukturell rot wird.

**Bis dahin ist der Bestand nicht geheilt.** Er ist gemessen gemildert.

## 7. Gegenproben — die Kette kann sich nicht selbst grün schreiben

| Sabotage | Erwartung |
|---|---|
| `from PIL import ImageMath; ImageMath.eval("a / b")` in einer Hausdatei | B1 Fehler → H5-Reichweite fällt → B4 Ausnahme trägt nicht → **Audit Exit 1** |
| `Image.open(urlopen(u).read())` in Auslieferung | B2 Fehler, analog |
| `pip install pillow` in einem `.sh`/`Dockerfile`, `-r tools/x/requirements.txt` | B3 Fehler, analog |
| `wiedervorlage` in der Vergangenheit | H3 Fehler, B4 Fehler |
| Register auf `zielversion: 99.0` / `minderung: ["behauptet"]` | H6/H1 Fehler, H5 nicht gemessen |
| 13.1.0 in PyPI, Pin bleibt 13.0.0 | H4 Fehler, Audit rot |
| `GUARDS`-Eintrag oder npm-Suite entfernt | B5-WACHE Fehler, `--wache` rot |
| Belegdatei gelöscht | H6 Fehler — dieser Eintrag ist der Grund, warum `--wache` ohne dieses Dokument rot ist |
| Eintrag auf `geheilt` gesetzt, Pin bleibt `13.0.0` | Rückfall-Fehler in H2 |

Alle neun Fälle stehen als Behauptung im Selbsttest der jeweiligen Wache und als
Test in `scripts/tests/` (103 Tests: 33 Schild, 27 Sperre, 43 Heilpfad; dazu 56
Wachen- und 29 Heiler-Tests).

## 8. Restrisiko und Bewusst nicht getan

- **Kein Dismiss, keine Whitelist, keine Stillegung.** Beide GitHub-Alarme bleiben
  offen, bis `13.1.0` ausgeliefert ist. Die Aussagen „die Alerts sind weg“ und
  „geheilt“ sind an diesem Fall **falsch** und werden hier nicht getroffen.
- **Amber ist eine Aussage über die Reichweite, nicht über die Fassung.** Die
  ausgelieferte Pillow-Fassung bleibt verwundbar; behauptet wird, dass die
  verwundbare Funktion im Haus nicht erreichbar ist und dass der Prozess hinter
  einem Schild läge, wenn sie es je wäre.
- **Vendored Skills sind nicht ausgelieferte Ware.** B1/B3 melden `.claude/` als
  Warnung. Der Range-Pin in `.claude/skills/seo/requirements.txt` bleibt als
  Nebenbefund sichtbar.
- **Der Audit braucht `GITHUB_TOKEN`.** Ohne Token Exit 2 (Störung), nicht Grün —
  auch mit Register.
- **Neue Treffer sind nicht pauschal gemildert.** Das Register kennt ein Paket,
  eine GHSA und eine Fassung; alles andere bleibt rot.
- **Plattform ohne SIGFPE** (z. B. manche ARM-/Windows-Konfigurationen) liefert im
  Live-Nachweis „durchgelassen“ statt „abgestürzt“; beide Ausgänge gelten als
  Nachweis, dass die C-Stelle erreicht **wurde**, der Schild blockiert vorher.

## 9. Bedienung

```bash
npm run deps:check            # Struktur: Pins, Locks, Actions, Untergrenzen
npm run deps:audit            # Advisory-Audit (braucht GITHUB_TOKEN)
npm run deps:bildschutz       # Schildzustand + Reichweiten-Messung
npm run deps:heilpfad         # Register offline (H1–H3, H5, H6)
npm run deps:heilpfad:online  # + H4: Gibt es die Zielversion schon?
npm run test:bildschutz       # Selbsttests + Messungen + Vertragstests der Kette
npm run test:deps             # alles oben genannte plus Wache und Heiler
npm run deps:heal:pruefen     # Heiler: messen und klassifizieren (lesend)
GITHUB_TOKEN="$(gh auth token)" npm run deps:heal   # heilen, wenn heilbar
python3 scripts/advisory_heilpfad.py --archivieren pillow-bildarithmetik-13-0-0  # erst nach der Heilung
```

## 10. Dateien dieses Falls

| Datei | Rolle |
|---|---|
| `scripts/bild_schutz.py` | Schild + AST/Bytecode-Analyse + Live-Nachweis + `versions_schluessel` |
| `scripts/bildmathematik_sperre.py` | B1–B5 Reichweiten- und Verdrahtungssperre |
| `scripts/advisory_heilpfad.py` | H1–H6 Registerprüfer, `status_fuer`, `audit_pruefer`, `archivieren` |
| `data/advisory_heilpfad.json` | Das Register, ein Eintrag: `pillow-bildarithmetik-13-0-0` |
| `scripts/abhaengigkeits_wache.py` | `Treffer.gemildert`/`heilpfad`, `_milderung`, `--kein-heilpfad`, amber Bericht |
| `scripts/abhaengigkeits_selbstheilung.py` | `KLASSE_GEMILDERT`, `_heilpfad_pruefer`, `_klasse_nach_milderung`, `pruefe_bildschutz` (Block 7 der `--wache`) |
| `scripts/governance_contract.py` | drei neue Einträge in `GUARDS` (C6) |
| `scripts/tests/test_bild_schutz.py` | 33 Vertragstests des Schilds |
| `scripts/tests/test_bildmathematik_sperre.py` | 27 Vertragstests der Sperre |
| `scripts/tests/test_advisory_heilpfad.py` | 43 Vertragstests des Registers |
| `package.json` | `deps:heilpfad`, `deps:bildschutz`, `test:bildschutz`, Anbindung von `test:deps`/`test:sicherheit` |
| `docs/SICHERHEIT-BETRIEB-RUNBOOK.md` | Abschnitt **E7** — Betrieb, Frist, Schließpfad |
