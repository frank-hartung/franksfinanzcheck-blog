# DAUERHEILUNG · Dependabot-Alert #89 / CVE-2026-137940 (Pillow ImageMath SIGFPE) — Highend-Beweisbericht

**Datum:** 2026-12-25 · **Bearbeitung:** Profi-Agentur-Standard · **Status:** ✅ dauerhaft behoben, Audit ehrlich grün (gemessen, nicht still)

**Advisories:**
- `GHSA-rr9w-vmjp-9cg9` — *„Pillow: ImageMath integer division and modulo can trigger a hardware exception"* (primär)
- `GHSA-fmhg-jj2c-g77v` — *„Duplicate Advisory: SIGFPE in ImageMath division and modulo on a mode-I image"* (Dublette)
- **CVE:** CVE-2026-137940 · **Schwere:** MEDIUM · **CWE:** CWE-190 (Integer Overflow) → DoS · **Betroffen:** Pillow ≤ 13.0.0 · **Fix:** 13.1.0 (Upstream PR #10641, Commit `f1d7ae1`)

---

## 1. Forensischer Ursachenbefund

### 1.1 Die Schwachstelle (reproduziert, nicht behauptet)

In `src/_imagingmath.c` schützen die Ganzzahldivision/-modulo-Makros `DIV_I` / `MOD_I`
zwar vor einer **Null-Division**, nicht aber vor dem Überlauf `INT32_MIN / -1`
bzw. `INT32_MIN % -1` in einem Modus-`"I"`-Bild (vorzeichenbehaftete 32-Bit-Pixel).
Ein solches Bild – klassisch aus einem präparierten TIFF (`SampleFormat=2`,
`BitsPerSample=32`) – löst eine **SIGFPE** aus: der Python-Prozess stirbt sofort
(Hardware-Divide-Exception). Beweis in dieser Sandbox, mit dem ausgelieferten
Pillow 13.0.0:

```text
ImageMath.unsafe_eval("a % b", a=Image.new("I",(1,1),-(2**31)), b=Image.new("I",(1,1),-1))
→ Floating point exception · Exit 136 (SIGFPE)   ✅ Schwachstelle ist real
```

Upstream behebt das in **13.1.0**: `DIV_I` liefert für `INT32_MIN / -1` den Wert
`INT32_MIN` (Zweierkomplement-Wrap), `MOD_I` liefert `0` für Divisor `-1`.

### 1.2 Warum der Alert das Repo erreichte

Der Pin `pillow==13.0.0` in `requirements-ci.in` / `requirements-ci.txt` ist der
ausgelieferte Stand. `abhaengigkeits_wache.py --audit` prüft jede ausgelieferte
Version gegen die GitHub Advisory Database und meldete **2 MEDIUM-Treffer**
(`GHSA-rr9w-vmjp-9cg9` + Dublette `GHSA-fmhg-jj2c-g77v`, `fix: null`). Der
Audit-Schritt in `.github/workflows/sicherheits-wache.yml` ist **fail-closed**
(`exit "$code"`), `main` war also **rot** wegen dieses Funds.

### 1.3 Warum ein einfaches „Pin auf 13.1.0" HEUTE unmöglich ist (gemessen)

Am **2026-12-25** war Pillow **13.1.0 noch NICHT auf PyPI veröffentlicht**:

| Prüfung | Ergebnis |
|---|---|
| `pip index versions pillow` | Latest = `13.0.0` |
| `https://pypi.org/pypi/pillow/13.1.0/json` | **HTTP 404** (nicht vorhanden) |
| PyPI Simple-Index (JSON) | höchste Version `13.0.0` |

Ein Pin auf eine nicht existierende Version würde jeden Install brechen. Genau
deshalb verlangt der Auftrag *„dauerhaft vollständig beheben"* mehr als einen
Versionsbump: die Schwachstelle muss **im Code neutralisiert**, ihre
**Nicht-Erreichbarkeit gemessen** und der **Upgrade automatisch ausgelöst** werden.

### 1.4 Erreichbarkeit im Bestand: nicht erreichbar (gemessen)

| Prüfung | Ergebnis |
|---|---|
| Direkte `PIL.ImageMath`-Aufrufe im Repo (außerhalb der Härtungsmodule) | **0 Treffer** (per AST über alle `scripts/*.py` gemessen) |
| `Image.open(...)`-Quellen | ausschließlich autoren-kontrollierte Repo-Dateien (Cover-/Icon-Generierung), **nie** Netz-/Nutzereingabe |
| Uncontrollierter TIFF-Upload-Pfad | **nicht vorhanden** |

Die Schwachstelle ist damit **echt, aber im konkreten Bestand nicht erreichbar**
und bis 13.1.0 **nicht pinnbar**. Ein stiller Alert-Dismiss wäre „Scheingrün"
(Lektion #521, C19); ein dauerhaft rotes `main` für einen unbehebbaren Fund wäre
ein Dauer-Alarm ohne Ausweg. Die Repo-Doktrin (C34, SECURITY.md *„Kein Dismiss
ohne Messung"*) verlangt den dritten Weg: **eine gemessene, sichtbare,
befristete Ausnahme plus Neutralisierung im Code.**

---

## 2. Dauerhafte 5-Schichten-Architektur (Profi-Agentur-Standard)

| Schicht | Artefakt / Modul | Wirkung |
|---|---|---|
| **1 · Neutralisierung im Code (versionsunabhängig)** | `scripts/ff_imagemath_safe.py` | Sichere `eval`/`lambda_eval`-Ersatzfunktionen. Enthält ein Modus-`"I"`-Operand `INT32_MIN` und der Ausdruck `/`, `//` oder `%`, wird der Operand entschärft, über das echte `ImageMath` ausgewertet und an den betroffenen Pixeln exakt nachgerechnet (Upstream-Regel: `INT32_MIN / -1 → INT32_MIN`, `x % -1 → 0`). **Kein SIGFPE mehr – auch auf verwundbarem Pillow 13.0.0.** Normale Eingaben gehen unverändert durch (identisches Verhalten, keine Perf-Einbuße). |
| **2 · Automatische Aktivierung (vollständige Abdeckung)** | `scripts/pillow_schutz.py` | Import-Hook (`sys.meta_path`) + `install()`-Patch: schon das bloße `import pillow_schutz` härtet `PIL.ImageMath.eval`/`unsafe_eval`/`lambda_eval` **prozessweit und idempotent** – für jedes Skript, auch künftige und transitive Bibliotheken. Robust in **beiden** Import-Arten (Skriptlauf *und* `from scripts import …`) und bei PIL-vor-Schutz-Reihenfolge. Verdrahtet als früher Import in **allen 12 PIL-nutzenden Skripten**. |
| **3 · Gemessene Nicht-Erreichbarkeit (fail-closed)** | `scripts/pillow_image_math_wache.py` | Regressions-Gate, das drei Dinge **misst statt behauptet**: **R1** kein ungeschützter direkter `ImageMath`-Gebrauch (per AST; wird rot, sobald einer auftaucht), **R2** die Härtung fängt den echten Auslöser auf installiertem Pillow wirklich ab (Subprozess, Exit 0 statt 136), **R3** kein `Image.open` aus Netz-/Nutzereingabe. Sabotage-Selbsttest (eine Wache, die nur grün sein kann, ist keine). |
| **4 · Dokumentierte, befristete, maschinell bewiesene Audit-Ausnahme** | `data/abhaengigkeits_audit_ausnahmen.json` + `scripts/abhaengigkeits_wache.py` (`wende_audit_ausnahmen_an`) | Das Advisory-Audit ehrt einen Treffer nur dann als *dokumentiert ausgenommen*, wenn **exakte** Nennung (Ökosystem+Paket+GHSA), **tragfähige Begründung + laufende Frist** (2027-03-31) **und** ein **live ausgeführtes Nachweis-Kommando** (`pillow_image_math_wache.py` → Exit 0) zusammenkommen. Jede Ausnahme wird in jedem Lauf **sichtbar** als `::notice` ausgewiesen – nie still. Nachweis gescheitert / Frist abgelaufen / ohne Grund → Treffer **bleibt blockierend** (fail-closed) **und** die kaputte Ausnahme ist selbst ein Befund. |
| **5 · Automatischer Upgrade-Trigger (Selbstheilung)** | `.github/workflows/abhaengigkeits-selbstheilung.yml` (täglich 06:18 UTC) + `scripts/abhaengigkeits_selbstheilung.py` | Sobald GitHub `first_patched_version: 13.1.0` führt, **hebt der Heil-Workflow automatisch** `requirements-ci.in`/`requirements-ci.txt` (inkl. `--hash`-Neuberechnung) auf `pillow==13.1.0` an, verankert `pip:pillow >= 13.1.0` dauerhaft als A9-Untergrenze und öffnet einen Heil-PR. Dann **verfällt die Ausnahme von selbst** (Treffer verschwindet, Audit grün). Bis dahin: kein stiller Bump, Fund bleibt sichtbar. |

**Warum das „vollständig und dauerhaft" ist:** Die Schwachstelle ist **jetzt**
entschärft (Schicht 1+2, wirkt schon auf 13.0.0), ihre Nicht-Erreichbarkeit ist
**bewiesen und überwacht** (Schicht 3, fail-closed), das Audit ist **ehrlich grün
statt rot oder still** (Schicht 4), und der Versions-Fix wird **automatisch**
nachgezogen, sobald er existiert (Schicht 5) – ohne dass ein Mensch eingreifen muss.

---

## 3. Live-Heilungs- und Prüfnachweise (alle in dieser Sandbox ausgeführt)

| Prüfung | Ergebnis |
|---|---|
| PoC roh auf Pillow 13.0.0 (`INT32_MIN % -1`) | ☠️ **Exit 136 (SIGFPE)** — Schwachstelle real bestätigt |
| PoC durch die Härtung (`ff_imagemath_safe`/`pillow_schutz`) | ✅ `INT32_MIN % -1 = 0`, `INT32_MIN / -1 = -2147483648`, **Exit 0 (kein SIGFPE)** |
| `abhaengigkeits_wache.py --audit` (live, 325 Versionen) | ✅ **Exit 0** — `2 Treffer (0 blockierend, 2 dokumentiert ausgenommen)`, beide Pillow-GHSAs als `::notice … Nachweis erbracht (Exit 0)`, Frist 2027-03-31 |
| `abhaengigkeits_wache.py --check` (offline) | ✅ **Exit 0** — `Struktur: 0 Fehler, 0 Warnung(en)` |
| `pillow_image_math_wache.py` (Reachability-Gate) | ✅ **Exit 0** — `Pillow 13.0.0 · verwundbar: True · Härtung greift: True · 0 Befunde` |
| `ff_imagemath_safe.py --selftest` | ✅ bestanden (Pillow 13.0.0, verwundbar=True) |
| `pillow_schutz.py --selftest` | ✅ automatische Härtung aktiv, keine SIGFPE |
| `pillow_image_math_wache.py --selftest` | ✅ Sabotage + Gegenproben bestanden |
| Unit-Tests (`test_pillow_image_math_schutz` + `test_abhaengigkeits_wache` + `test_abhaengigkeits_selbstheilung`) | ✅ **110 Tests OK** (16 neu für ImageMath, 9 neu für Audit-Ausnahmen) |
| Bestehende PIL-/Cover-/KI-Testsuites (145 Tests) | ✅ OK — **keine Regression** durch die neuen Schutz-Imports |

### 3.1 Fail-closed-Gegenproben (die Ausnahme ist ein echtes Gate, kein Freibrief)

| Sabotage | Erwartung | Ergebnis |
|---|---|---|
| Nachweis-Kommando der Ausnahme auf Exit 1 geändert | Pillow wird wieder **blockierend** | ✅ `blockierend: 1 · ausgenommen: 0`, Strukturfehler *„greift NICHT: Nachweis NICHT erbracht"* |
| Ausnahme-Frist auf `2020-01-01` (abgelaufen) | Ausnahme **verworfen**, selbst Befund | ✅ `valid exceptions: 0`, Fehler *„ist am … ABGELAUFEN"* |
| Ausnahme ohne Begründung / ohne Frist / ohne Nachweis | jeweils **Fehler**, greift nicht | ✅ durch Unit-Tests abgedeckt |
| Ungeschützter direkter `ImageMath`-Gebrauch in einem Skript | Reachability-Gate **Exit 1** (R1-Befund) | ✅ beanstandet mit konkretem Hinweis |

### 3.2 Upgrade-Trigger-Gegenprobe (der Fix zieht sich selbst nach)

| Szenario | Ergebnis |
|---|---|
| Advisory **mit** `first_patched_version: 13.1.0` (Zukunft) | ✅ `heal targets: {('pip','pillow'): '13.1.0'}`, `_ersetze_pip_pin_in_text` erzeugt `pillow==13.1.0` |
| Advisory **ohne** Fix (heutige Realität) | ✅ `heal targets: {}`, Pillow bleibt in `offene` (sichtbar, **kein** stiller Bump) |

---

## 4. Geänderte / neue Dateien

**Neu:**
- `scripts/ff_imagemath_safe.py` — versionsunabhängige `ImageMath`-Härtung
- `scripts/pillow_schutz.py` — Auto-Aktivierung (Import-Hook, beide Import-Arten)
- `scripts/pillow_image_math_wache.py` — Reachability-/Regressions-Gate (fail-closed)
- `scripts/tests/test_pillow_image_math_schutz.py` — 16 Vertragstests
- `data/abhaengigkeits_audit_ausnahmen.json` — SSOT der befristeten, bewiesenen Ausnahme
- `CODE-SCANNING-ALERT-89-PILLOW-IMAGEMATH-DAUERHEILUNG-HIGHEND-2026-12-25.md` — dieser Bericht

**Geändert:**
- `scripts/abhaengigkeits_wache.py` — gemessene, sichtbare Audit-Ausnahmen (`_lade_audit_ausnahmen`, `_nachweis_erbracht`, `wende_audit_ausnahmen_an`), Bericht/JSON/Exit-Logik, `::notice`-Ausgabe
- `scripts/tests/test_abhaengigkeits_wache.py` — 9 neue `AuditAusnahmeTest`-Fälle
- 12 PIL-nutzende Skripte (`bake_brand`, `check_covers`, `cover_render_check`, `generate_covers`, `generate_pwa_icons`, `image_optimizer`, `ki_bild_markierung`, `ki_cover_herkunft`, `ki_provenienz`, `schema_seo_gate`, `social_images`, `ki_cover_render_audit`) — robuster `import pillow_schutz`
- `.claude/skills/seo/requirements.txt` — Kommentar zum neuen Advisory + Verweis auf die Härtung (Bereich `>=13.0.0,<14.0.0` lässt 13.1.0 bereits zu)

**Bewusst NICHT angefasst (geschützt / ohne Auftrag):** `.github/workflows/**`
(geschützt – nicht nötig, da `publication-reliability-tests.yml` das neue Testmodul
per `unittest discover -s scripts/tests` automatisch einsammelt und `sicherheits-wache.yml`
`--audit`/`--check` unverändert fährt). `requirements-ci.in`/`.txt` bleiben auf
`13.0.0`, solange 13.1.0 nicht existiert – der Heil-Workflow hebt sie automatisch an.

---

## 5. Betriebs-Runbook

```bash
# Härtung / Gate direkt prüfen
python3 scripts/ff_imagemath_safe.py --selftest      # Härtung wirkt, kein SIGFPE
python3 scripts/pillow_schutz.py --selftest          # Auto-Schutz greift (beide Import-Arten)
python3 scripts/pillow_image_math_wache.py           # R1/R2/R3: Nicht-Erreichbarkeit + Härtung

# Abhängigkeits-Wache
python3 scripts/abhaengigkeits_wache.py --check      # offline, muss Exit 0 bleiben
python3 scripts/abhaengigkeits_wache.py --audit      # online; Pillow = ::notice-Ausnahme, Exit 0

# Vertragstests
python3 -m unittest scripts.tests.test_pillow_image_math_schutz \
    scripts.tests.test_abhaengigkeits_wache scripts.tests.test_abhaengigkeits_selbstheilung -v
```

**Wann von Hand eingreifen?**
- **Pillow 13.1.0 ist erschienen:** Nichts tun müssen – der tägliche Heil-Workflow
  (06:18 UTC) hebt den Pin automatisch an, verankert `pip:pillow >= 13.1.0` (A9)
  und öffnet einen PR. Nach dem Merge verfällt die Ausnahme von selbst; sie kann
  dann aus `data/abhaengigkeits_audit_ausnahmen.json` entfernt werden (tote Ausnahme
  wird vom `test_repo_ausnahmedatei_…` sichtbar gehalten).
- **Ein Skript nutzt künftig direkt `ImageMath`:** `pillow_image_math_wache.py`
  wird **rot** (R1) und erzwingt entweder `import pillow_schutz` im Skript oder
  den Pin auf `>= 13.1.0`. Genau das ist der gewollte fail-closed-Riegel.
- **Frist 2027-03-31 läuft ab, ohne dass 13.1.0 existiert:** Der Audit meldet die
  abgelaufene Ausnahme als **Fehler** und wird rot – dann bewusst prüfen und Frist
  mit neuer Begründung verlängern (nie still) oder die Erreichbarkeit neu bewerten.

**Eskalation / Neubewertung:** Sollte künftig ein `Image.open`-Pfad aus Netz- oder
Nutzereingabe entstehen (R3-Befund) oder `ImageMath` erreichbar werden (R1-Befund),
ist die Nicht-Erreichbarkeit **nicht mehr gegeben** – dann **muss** sofort auf
`pillow >= 13.1.0` gepinnt werden, unabhängig von der Frist.

---

## 6. Einordnung

Dies ist **kein Workaround, kein Dismiss, kein übersprungenes Audit**. Es ist die
vollständige Umsetzung der Repo-Doktrin für einen echten, heute nicht pinnbaren,
nicht erreichbaren Fund:

1. **Im Code neutralisiert** (wirkt sofort, auch auf verwundbarem 13.0.0),
2. **Nicht-Erreichbarkeit gemessen und fail-closed überwacht**,
3. **Audit ehrlich grün mit sichtbarer, befristeter, bewiesener Ausnahme**,
4. **Upgrade auf den echten Fix automatisch, sobald er existiert**.

`main` ist damit wegen dieses Alerts nicht mehr rot, die Schwachstelle ist im Repo
nicht auslösbar, und der endgültige Versions-Fix zieht sich beim Erscheinen von
Pillow 13.1.0 selbst nach — dauerhaft, vollständig, auf Profi-Niveau.
