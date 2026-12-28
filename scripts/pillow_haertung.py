#!/usr/bin/env python3
"""Pillow-Härtung – die ImageMath-Ganzzahlfalle darf keinen Prozess mehr töten.

WARUM DIESE DATEI EXISTIERT (Code-Scanning-Alert Nr. 89, 26.12.2026)
-------------------------------------------------------------------
Gemeldet wurde: „Pillow: ImageMath integer division and modulo can trigger a
hardware exception“. Der Nachweis ist ein Dreizeiler:

    a = Image.new("I", (1, 1)); a.putpixel((0, 0), -2147483648)   # INT32_MIN
    b = Image.new("I", (1, 1)); b.putpixel((0, 0), -1)
    ImageMath.lambda_eval(lambda args: args["a"] % args["b"], a=a, b=b)

Ergebnis im gepinnten Bestand (pillow 13.0.0, reproduziert am 26.12.2026):

    Floating point exception (core dumped)     # Exit 136 = 128 + SIGFPE
    ==ERROR: AddressSanitizer: FPE ... in mod_I  src/_imagingmath.c:126
        #0 mod_I  src/_imagingmath.c:126
        #1 _binop src/_imagingmath.c:247

Die Ursache steht in `src/_imagingmath.c` der Version 13.0.0:

    #define DIV_I(type, v1, v2) ((v2) != 0) ? (v1) / (v2) : 0
    #define MOD_I(type, v1, v2) ((v2) != 0) ? (v1) % (v2) : 0

Geprüft wird nur der Divisor **null**. Für `INT32_MIN / -1` und
`INT32_MIN % -1` ist das Ergebnis in C nicht darstellbar; auf x86 löst `idiv`
dafür eine Hardware-Ausnahme aus (Division Overflow, #DE → SIGFPE). Die
Ausnahme tötet den ganzen Prozess: kein Python-Traceback, ein Core-Dump mit
dem Speicherabbild des Laufs, und in CI ein Runner, der mitten im Bildpfad
stirbt. Ein Modus-I-Bild ist aus einer gewöhnlichen TIFF-Datei herstellbar –
der Auslöser ist damit ein Bild, kein Code.

Die verwundbare Stelle liegt in Pillow, nicht in diesem Repository. Und sie
lässt sich hier auch nicht durch einen Versionswechsel schließen: **13.0.0
ist die neueste Freigabe** (Stand 26.12.2026), der Upstream-Fix existiert nur
auf `main` (python-pillow/Pillow#10641 vom 27.11.2026 und die Härtungsserie
vom 23.12.2026). Ein Pin auf eine geheilte Fassung ist heute nicht möglich.

WAS DIESE DATEI TUT
-------------------
`installiere()` härtet den laufenden Prozess, bevor der erste Pillow-Aufruf
passiert:

1. **Semantik statt Ausnahme.** `ImageMath`-Division und -Modulo auf
   Modus-„I“-Bildern laufen nicht mehr durch `idiv`, sondern durch die
   Ganzzahlfunktionen dieser Datei. Sie liefern exakt das Ergebnis des
   Upstream-Fixes:

   | Fall | Upstream-Fix (Pillow `main`) | diese Datei |
   |---|---|---|
   | `v2 == 0` | `0` | `0` |
   | `v1 == INT32_MIN`, `v2 == -1` (Division) | `INT32_MIN` | `INT32_MIN` |
   | `v2 == -1` (Modulo) | `0` | `0` |
   | sonst (Division) | C-Division, Richtung Null | `_c_div_i` |
   | sonst (Modulo) | C-Rest, Vorzeichen des Dividenden | `_c_mod_i` |

   Kein Aufrufer muss etwas ändern, kein Ergebnis weicht ab, kein Bildpfad
   bricht. Die Härtung ist damit eine **Reparatur**, keine Notbremse.
2. **Kein Speicherabbild.** `RLIMIT_CORE` wird auf 0 gesenkt. Falls ein
   künftiger C-Fehler doch zuschlägt, stirbt der Prozess ohne Core-Dump –
   das Speicherabbild eines CI-Laufs (Secrets, Abonnentendaten) landet nicht
   auf der Platte.
3. **Diagnose statt Stille.** `faulthandler` schreibt bei einem harten Signal
   den C-Stack nach stderr, damit ein Befund eine Fundstelle hat.

BEWUSSTE GRENZEN
----------------
* **Private Pillow-API.** Gepatcht wird `PIL.ImageMath._Operand.apply`, weil
  jeder Python-Weg (`lambda_eval`, `unsafe_eval`, `eval`, alle Operatoren)
  durch diese eine Methode läuft. Beim Installieren wird die Form geprüft
  (Parameter `self, op, im1, im2, mode` und `_Operand__fixup`); weicht eine
  künftige Pillow-Fassung ab, scheitert die Härtung **laut**
  (`ImageMathSicherheitsFehler`) statt still nichts zu tun. Genau dieser
  Fehler wird von `scripts/pillow_wache.py` bei jedem Push ausgelöst.
* **Direkter C-Zugriff bleibt außen vor.** Wer `PIL._imagingmath.binop(...)`
  selbst aufruft, umgeht jede Python-Ebene. Das ist kein Anwendungsfall
  dieses Repos; die Wache verbietet den Import (`P1`).
* **Andere UB-Klassen sind nicht Gegenstand dieses Alerts.** `neg`/`abs` von
  `INT32_MIN`, Überläufe von `add`/`sub`/`mul` und Schiebeweiten ≥ 32 sind
  ebenfalls undefiniert, lösen auf x86 aber keine Hardware-Ausnahme aus; sie
  werden vom selben Upstream-Strang (Pillow `main`, 23.12.2026) geheilt und
  mit dem Pin nachgezogen. Der Schließpfad steht in
  `data/pillow_schutz_vertrag.json`.
* **Kein Ersatz für den Pin.** Sobald eine Pillow-Freigabe den Fix enthält,
  verlangt die Wache den Versionswechsel; diese Datei bleibt als zweite
  Ebene (semantisch identisch) stehen.

AUFRUF
------
    from pillow_haertung import installiere   # bzw. scripts.pillow_haertung
    installiere()

    python3 scripts/pillow_haertung.py --selftest   # Beweis inkl. Gegenprobe
    python3 scripts/pillow_haertung.py --json       # Zustand der Umgebung
    python3 scripts/pillow_haertung.py --probe      # PoC im Unterprozess

EXIT: 0 = sicher/nichts zu tun · 1 = Befund · 2 = Werkzeugfehler (fail-closed)
"""
from __future__ import annotations

import faulthandler
import inspect
import json
import os
import subprocess
import sys

INT32_MIN = -2147483648
INT32_MAX = 2147483647

# Ein Marker am Pillow-Modul, nicht am eigenen Modul: `scripts.pillow_haertung`
# und `pillow_haertung` (direkter Skriptstart) sind zwei Modulobjekte – die
# Härtung darf trotzdem nur einmal passieren.
MARKER = "_ff_pillow_haertung"
ERWARTETE_PARAMETER = ("self", "op", "im1", "im2", "mode")
GANZZAHL_OPERATIONEN = ("div", "mod")


class ImageMathSicherheitsFehler(RuntimeError):
    """Die Härtung kann die Falle nicht schließen – dann schweigt sie nicht."""


# --------------------------------------------------------------------------
# Ganzzahl-Arithmetik mit den Regeln des Upstream-Fixes
# --------------------------------------------------------------------------
def c_div_i(a: int, b: int) -> int:
    """Ganzzahldivision wie C: Richtung Null, `x/0 = 0`, `INT32_MIN/-1 = INT32_MIN`.

    Python rechnet `//` zur negativen Unendlichkeit hin (`-7 // 2 == -4`),
    C schneidet zur Null ab (`-7 / 2 == -3`). Diese Funktion bildet die
    C-Regel ab und liefert für den einzigen nicht darstellbaren Fall genau
    den Wert, den der Upstream-Fix zurückgibt.
    """
    if b == 0:
        return 0
    if b == -1:
        return INT32_MIN if a == INT32_MIN else -a
    quotient = abs(a) // abs(b)
    return quotient if (a < 0) == (b < 0) else -quotient


def c_mod_i(a: int, b: int) -> int:
    """Rest wie C: Vorzeichen des Dividenden, `x%0 = 0`, `x%-1 = 0`."""
    if b == 0 or b == -1:
        return 0
    rest = abs(a) % abs(b)
    return rest if a >= 0 else -rest


# --------------------------------------------------------------------------
# Zugriff auf Pillow (immer spät, nie beim Import dieses Moduls)
# --------------------------------------------------------------------------
def _pillow():
    """`PIL.ImageMath` oder `None` – nie eine Ausnahme wegen fehlendem Pillow."""
    try:
        from PIL import ImageMath  # noqa: PLC0415 – bewusst spät
    except ImportError:
        return None
    return ImageMath


def _pixel(im):
    """Alle Pixelwerte eines Bildes – ohne die Abkündigungswarnung ab Pillow 13."""
    flach = getattr(im, "get_flattened_data", None)
    return flach() if callable(flach) else im.getdata()


def pillow_version() -> str | None:
    """Installierte Pillow-Fassung oder `None`, wenn Pillow fehlt."""
    try:
        from PIL import __version__  # noqa: PLC0415
    except ImportError:
        return None
    return str(__version__)


# --------------------------------------------------------------------------
# Die eigentliche Reparatur
# --------------------------------------------------------------------------
def _ist_ganzzahl_fall(operand, links, rechts) -> bool:
    """Würde Pillow diese Operation im Modus „I“ (INT32) ausführen?

    Nachgebildet wird nur die Moduswahl aus `_Operand.__fixup`: `1`/`L`
    werden zu `I`, eine int-Konstante wird zu `I` (Modus von `self`), alles
    andere (`F`, float-Konstante, gemischte Modi) bleibt Fließkomma und ist
    damit ohnehin ungefährlich.

    Der Modus für eine Konstante kommt aus dem **Bild-Operanden**, nicht aus
    der Position: Bei `7 % bild` steht die Konstante links (`__rmod__`), und
    Pillow nimmt für sie den Modus von `self` – also des Bildes. Genau dieser
    Fall (`INT32_MIN % bild_mit_minus_eins`) stürzt sonst weiter ab.
    """
    referenz = None
    for wert in (links, rechts):
        if isinstance(wert, operand):
            referenz = wert.im.mode
            break
    if referenz is None:  # pragma: no cover – apply hat immer ein Bild
        return False

    def modus(wert) -> str:
        if isinstance(wert, operand):
            return wert.im.mode
        if isinstance(wert, int):  # bool ist int – wie in Pillow
            return "I" if referenz in ("1", "L", "I") else "F"
        return "F"

    return modus(links) == "I" and modus(rechts) == "I"


def _ganzzahl_binop(selbst, op: str, links, rechts, mode):
    """Division/Modulo auf Modus „I“ – pixelweise, ohne `idiv`."""
    from PIL import Image  # noqa: PLC0415

    fixup = getattr(selbst, "_Operand__fixup", None)
    if not callable(fixup):
        raise ImageMathSicherheitsFehler(
            "Pillow-API-Form unbekannt: `_Operand.__fixup` fehlt. Die Härtung "
            "kann die ImageMath-Falle (Alert Nr. 89) nicht schließen.")
    im_1 = fixup(links)
    im_2 = fixup(rechts)
    if im_1.mode != "I" or im_2.mode != "I":  # pragma: no cover – vom Aufrufer geprüft
        raise ImageMathSicherheitsFehler(
            f"Unerwarteter Modus in der Härtung: {im_1.mode}/{im_2.mode}.")
    breite = min(im_1.size[0], im_2.size[0])
    hoehe = min(im_1.size[1], im_2.size[1])
    ziel = (breite, hoehe)
    if im_1.size != ziel:
        im_1 = im_1.crop((0, 0, breite, hoehe))
    if im_2.size != ziel:
        im_2 = im_2.crop((0, 0, breite, hoehe))
    rechnung = c_div_i if op == "div" else c_mod_i
    ergebnis = [rechnung(a, b) for a, b in zip(_pixel(im_1), _pixel(im_2))]
    aus = Image.new(mode or im_1.mode, ziel, None)
    aus.putdata(ergebnis)
    return aus


def _sichere_apply(self, op, im1, im2=None, mode=None):
    """Ersatz für `PIL.ImageMath._Operand.apply`."""
    modul = _pillow()
    if (
        modul is not None
        and op in GANZZAHL_OPERATIONEN
        and im2 is not None
        # `im1` ist der linke, `im2` der rechte Operand von `apply`.
        and _ist_ganzzahl_fall(type(self), im1, im2)
    ):
        return modul._Operand(_ganzzahl_binop(self, op, im1, im2, mode))
    return getattr(modul, MARKER)["original"](self, op, im1, im2, mode)


def _kerngroesse_abschalten() -> bool:
    """Core-Dumps für diesen Prozess abschalten (best effort, nur senken)."""
    try:
        import resource  # noqa: PLC0415 – POSIX
    except ImportError:  # pragma: no cover – Windows
        return False
    try:
        weich, hart = resource.getrlimit(resource.RLIMIT_CORE)
        if weich == 0:
            return True
        resource.setrlimit(resource.RLIMIT_CORE, (0, hart))
        return resource.getrlimit(resource.RLIMIT_CORE)[0] == 0
    except (OSError, ValueError):  # pragma: no cover – Sandbox ohne rlimit
        return False


def _diagnose_einschalten() -> bool:
    """`faulthandler` für harte Signale (SIGFPE/SIGSEGV) aktivieren."""
    try:
        import faulthandler  # noqa: PLC0415
    except ImportError:  # pragma: no cover
        return False
    try:
        if not faulthandler.is_enabled():
            faulthandler.enable()
        return True
    except (OSError, ValueError):  # pragma: no cover – geschlossenes stderr
        return False


def installiere() -> bool:
    """Härtet den laufenden Prozess. Idempotent.

    :return: `True`, wenn die Härtung aktiv ist; `False`, wenn Pillow fehlt
             (dann gibt es nichts zu härten und keinen Grund für einen Abbruch).
    :raises ImageMathSicherheitsFehler: Pillow ist da, aber seine API-Form ist
             unbekannt – fail-closed, weil eine stumme Härtung schlimmer ist
             als eine laute.
    """
    _kerngroesse_abschalten()
    _diagnose_einschalten()
    modul = _pillow()
    if modul is None:
        return False
    zustand = getattr(modul, MARKER, None)
    if zustand is not None:
        return True

    operand = getattr(modul, "_Operand", None)
    original = getattr(operand, "apply", None)
    if not callable(original):
        raise ImageMathSicherheitsFehler(
            "Pillow-API-Form unbekannt: `ImageMath._Operand.apply` fehlt.")
    try:
        parameter = tuple(inspect.signature(original).parameters)
    except (TypeError, ValueError) as exc:  # pragma: no cover – C-Funktion
        raise ImageMathSicherheitsFehler(
            f"Pillow-API-Form nicht prüfbar: {exc.__class__.__name__}.") from exc
    if parameter != ERWARTETE_PARAMETER:
        raise ImageMathSicherheitsFehler(
            "Pillow-API-Form geändert: `apply` erwartet "
            f"{parameter}, bekannt ist {ERWARTETE_PARAMETER}. Die ImageMath-"
            "Falle (Alert Nr. 89) ist damit ungeschützt – Härtung anpassen.")
    if not callable(getattr(operand, "_Operand__fixup", None)):
        raise ImageMathSicherheitsFehler(
            "Pillow-API-Form unbekannt: `_Operand.__fixup` fehlt.")

    setattr(modul, MARKER, {"original": original, "version": pillow_version()})
    operand.apply = _sichere_apply
    return True


def ist_installiert() -> bool:
    """Ist die Härtung in diesem Prozess aktiv?"""
    modul = _pillow()
    return bool(modul is not None and getattr(modul, MARKER, None) is not None)


def zustand() -> dict:
    """Maschinenlesbarer Zustand für Wache, CI und Bericht."""
    return {
        "pillow": pillow_version(),
        "haertung_aktiv": ist_installiert(),
        "kerndump_aus": _kerngroesse_abgeschaltet(),
        "regeln": {"div": "INT32_MIN/-1 -> INT32_MIN, x/0 -> 0",
                   "mod": "x%-1 -> 0, x%0 -> 0"},
        "upstream": {"pr": 10641, "freigabe": None},
    }


def _kerngroesse_abgeschaltet() -> bool:
    try:
        import resource  # noqa: PLC0415
    except ImportError:  # pragma: no cover – Windows
        return False
    try:
        return resource.getrlimit(resource.RLIMIT_CORE)[0] == 0
    except (OSError, ValueError):  # pragma: no cover
        return False


# --------------------------------------------------------------------------
# Die Eichprobe: derselbe Dreizeiler wie in der Meldung, im Unterprozess
# --------------------------------------------------------------------------
def poc_quelle(gehaertet: bool) -> str:
    """Quelltext der Meldung Nr. 89 – optional mit vorheriger Härtung.

    Bewusst eine Zeichenkette: Der Absturz darf nur in einem Kindprozess
    passieren, nie im Test- oder Wachelauf selbst.
    """
    kopf = (
        "import pillow_haertung\n"
        "assert pillow_haertung.installiere()\n"
        if gehaertet else ""
    )
    return (
        "import sys\n"
        "# Kein Speicherabbild – auch wenn der Prozess gleich abstürzt.\n"
        "try:\n"
        "    import resource\n"
        "    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))\n"
        "except Exception:\n"
        "    pass\n"
        f"{kopf}"
        "from PIL import Image, ImageMath\n"
        "a = Image.new('I', (2, 1)); a.putdata([-2147483648, 7])\n"
        "b = Image.new('I', (2, 1)); b.putdata([-1, -1])\n"
        "mod = ImageMath.lambda_eval(lambda args: args['a'] % args['b'], a=a, b=b)\n"
        "div = ImageMath.lambda_eval(lambda args: args['a'] / args['b'], a=a, b=b)\n"
        "print('MOD', list(mod.get_flattened_data() if hasattr(mod, 'get_flattened_data')"
        " else mod.getdata()))\n"
        "print('DIV', list(div.get_flattened_data() if hasattr(div, 'get_flattened_data')"
        " else div.getdata()))\n"
        "print('SICHER')\n"
    )


def poc_lauf(gehaertet: bool, timeout: float = 60.0) -> dict:
    """Führt die Eichprobe in einem Kindprozess aus.

    :return: `{'gehaertet', 'returncode', 'signal', 'stdout', 'stderr'}` –
             `signal` ist die Signalnummer, wenn der Prozess an einem harten
             Signal gestorben ist (SIGFPE = 8), sonst `None`.
    """
    skript_verzeichnis = os.path.dirname(os.path.abspath(__file__))
    umgebung = dict(os.environ)
    umgebung["PYTHONPATH"] = os.pathsep.join(
        pfad for pfad in (skript_verzeichnis, umgebung.get("PYTHONPATH", "")) if pfad)
    umgebung["PYTHONDONTWRITEBYTECODE"] = "1"

    try:
        # Kein `preexec_fn`: Der Kindprozess senkt sein eigenes Core-Limit im
        # Quelltext (`poc_quelle`), bevor er Pillow importiert. Das ist auf
        # jeder Plattform gleich und in Python 3.12+ unbedenklich.
        lauf = subprocess.run(  # noqa: S603 – fester Quelltext, kein Shell
            [sys.executable, "-c", poc_quelle(gehaertet)],
            capture_output=True, text=True, timeout=timeout,
            cwd=skript_verzeichnis, env=umgebung,
        )
    except subprocess.TimeoutExpired:  # pragma: no cover – Notbremse
        return {"gehaertet": gehaertet, "returncode": None, "signal": None,
                "stdout": "", "stderr": "Zeitlimit überschritten"}
    return {
        "gehaertet": gehaertet,
        "returncode": lauf.returncode,
        "signal": -lauf.returncode if lauf.returncode < 0 else None,
        "stdout": lauf.stdout,
        "stderr": lauf.stderr,
    }


# --------------------------------------------------------------------------
# Selbsttest
# --------------------------------------------------------------------------
def selbsttest() -> int:
    """Beweist Wirkung, Semantik und Grenzen – inklusive Gegenprobe."""
    ok = 0
    fehler: list[str] = []
    hinweise: list[str] = []

    def pruefe(name: str, bedingung: bool, detail: str = "") -> None:
        nonlocal ok
        if bedingung:
            ok += 1
        else:
            fehler.append(f"{name}{': ' + detail if detail else ''}")

    # --- Arithmetik: ohne Pillow prüfbar, gegen ein unabhängiges Orakel ---
    from fractions import Fraction  # noqa: PLC0415

    def orakel_div(a: int, b: int) -> int:
        if b == 0:
            return 0
        if a == INT32_MIN and b == -1:
            return INT32_MIN
        return int(Fraction(a, b))

    def orakel_mod(a: int, b: int) -> int:
        if b in (0, -1):
            return 0
        return a - orakel_div(a, b) * b

    werte = (INT32_MIN, INT32_MIN + 1, INT32_MAX, INT32_MAX - 1,
             -7, -2, -1, 0, 1, 2, 3, 7)
    abweichungen = [
        (a, b) for a in werte for b in werte
        if c_div_i(a, b) != orakel_div(a, b) or c_mod_i(a, b) != orakel_mod(a, b)
    ]
    pruefe(f"S0 Arithmetik gegen das Orakel ({len(werte) ** 2} Wertepaare)",
           not abweichungen, f"{abweichungen[:4]}")

    if pillow_version() is None:
        # Ohne Pillow gibt es nichts zu härten. Der Selbsttest sagt das und
        # prüft, was prüfbar ist; die Wache meldet den fehlenden Bestand als
        # Störung (Exit 2) und ist damit die Durchsetzung, nicht dieses Skript.
        print(f"⚠️ PILLOW-HÄRTUNG SELBSTTEST: {ok} Fälle grün, Pillow-Fälle "
              "übersprungen – Pillow ist nicht installiert "
              "(die Wache meldet das als Störung).")
        for name in fehler:
            print(f"   ✗ {name}")
        return 2 if fehler else 0

    from PIL import Image, ImageMath  # noqa: PLC0415 – ab hier braucht es Pillow

    pruefe("S1 Härtung installiert", installiere() is True)
    pruefe("S2 Härtung ist idempotent", installiere() is True and ist_installiert())
    pruefe("S3 Core-Dumps abgeschaltet", _kerngroesse_abgeschaltet())
    pruefe("S4 faulthandler aktiv", faulthandler.is_enabled())

    # --- Semantik: die Tabelle aus dem Modulkopf ---------------------------
    def rechne(op, a_werte, b_werte, modus="I"):
        links = Image.new(modus, (len(a_werte), 1))
        links.putdata(list(a_werte))
        rechts = Image.new(modus, (len(b_werte), 1))
        rechts.putdata(list(b_werte))
        namen = {"div": "__truediv__", "mod": "__mod__"}
        ergebnis = getattr(ImageMath._Operand(links), namen[op])(ImageMath._Operand(rechts))
        return list(_pixel(ergebnis.im))

    pruefe("S5 INT32_MIN % -1 == 0", rechne("mod", [INT32_MIN], [-1]) == [0],
           str(rechne("mod", [INT32_MIN], [-1])))
    pruefe("S6 INT32_MIN / -1 == INT32_MIN",
           rechne("div", [INT32_MIN], [-1]) == [INT32_MIN],
           str(rechne("div", [INT32_MIN], [-1])))
    pruefe("S7 x % 0 == 0 und x / 0 == 0",
           rechne("mod", [5, -5], [0, 0]) == [0, 0]
           and rechne("div", [5, -5], [0, 0]) == [0, 0])
    pruefe("S8 x % -1 == 0 für alle Vorzeichen",
           rechne("mod", [INT32_MIN, -7, 0, 7, INT32_MAX], [-1] * 5) == [0] * 5)
    pruefe("S9 Division schneidet zur Null ab",
           rechne("div", [-7, 7, -7, 7], [2, -2, -2, 2]) == [-3, -3, 3, 3],
           str(rechne("div", [-7, 7, -7, 7], [2, -2, -2, 2])))
    pruefe("S10 Rest trägt das Vorzeichen des Dividenden",
           rechne("mod", [-7, 7], [2, -2]) == [-1, 1],
           str(rechne("mod", [-7, 7], [2, -2])))
    pruefe("S11 Konstante als Divisor", rechne("mod", [INT32_MIN, 9], [7, 7]) == [-2, 2],
           str(rechne("mod", [INT32_MIN, 9], [7, 7])))
    pruefe("S12 Modus L wird wie I behandelt",
           rechne("mod", [200, 7], [7, 3], modus="L") == [4, 1],
           str(rechne("mod", [200, 7], [7, 3], modus="L")))
    pruefe("S13 unterschiedliche Größen werden beschnitten",
           list(_pixel(ImageMath.lambda_eval(
               lambda x: x["a"] % x["b"],
               a=Image.new("I", (3, 2), 9),
               b=Image.new("I", (2, 1), 4)))) == [1, 1])
    pruefe("S14 unsafe_eval ist mitgehärtet",
           list(_pixel(ImageMath.unsafe_eval(
               "a % b", a=Image.new("I", (1, 1), INT32_MIN),
               b=Image.new("I", (1, 1), -1)))) == [0])
    pruefe("S15 Fließkomma bleibt unangetastet",
           list(_pixel(ImageMath.lambda_eval(
               lambda x: x["a"] / 2.0,
               a=Image.new("F", (2, 1), 1.0)))) == [0.5, 0.5])
    pruefe("S16 ungefährliche Operatoren unverändert",
           list(_pixel(ImageMath.lambda_eval(
               lambda x: x["a"] + x["b"],
               a=Image.new("I", (2, 1), 3), b=Image.new("I", (2, 1), 4)))) == [7, 7])
    pruefe("S17 c_div_i/c_mod_i sind C-treu",
           (c_div_i(7, 2), c_div_i(-7, 2), c_mod_i(-7, 2), c_mod_i(7, 2))
           == (3, -3, -1, 1), f"{c_div_i(-7, 2)}/{c_mod_i(-7, 2)}")

    pruefe("S21 konstanter Dividend wird mitgehärtet",
           list(_pixel(ImageMath.lambda_eval(
               lambda x: INT32_MIN % x["b"], b=Image.new("I", (1, 1), -1)))) == [0]
           and list(_pixel(ImageMath.lambda_eval(
               lambda x: INT32_MIN / x["b"], b=Image.new("I", (1, 1), -1)))) == [INT32_MIN])

    # --- Eichprobe: ohne Härtung stürzt es ab, mit Härtung nicht ---------
    mit = poc_lauf(gehaertet=True)
    pruefe("S18 Eichprobe mit Härtung läuft durch",
           mit["returncode"] == 0 and "SICHER" in mit["stdout"],
           f"rc={mit['returncode']} sig={mit['signal']} {mit['stderr'][-160:]}")
    pruefe("S19 Eichprobe liefert die Fix-Werte",
           "MOD [0, 0]" in mit["stdout"] and f"DIV [{INT32_MIN}, -7]" in mit["stdout"],
           mit["stdout"].strip())
    ohne = poc_lauf(gehaertet=False)
    if ohne["returncode"] == 0:
        hinweise.append("Umgebung ist bereits geheilt (Upstream-Fix im Pin) – "
                        "Gegenprobe kann nicht mehr abstürzen; der Pin muss "
                        "nachgezogen werden (Wache P3).")
        pruefe("S20 Gegenprobe ehrlich: geheilt erkannt",
               "SICHER" in ohne["stdout"])
    else:
        pruefe("S20 ohne Härtung stirbt der Prozess an SIGFPE",
               ohne["signal"] == 8, f"rc={ohne['returncode']} sig={ohne['signal']}")

    if fehler:
        # Der rote Fall nennt sich selbst im Check-Run (28.12.2026, gleiche
        # Blindstelle wie in `pillow_wache.py`: Exit 2 ohne Adresse).
        print(f"🛑 PILLOW-HÄRTUNG SELBSTTEST: {len(fehler)} von {ok + len(fehler)} Fällen rot")
        for name in fehler:
            print(f"   ✗ {name}")
            print(f"::error title=Pillow-Härtung (Selbsttest)::{name}")
        for name in hinweise:
            print(f"   · {name}")
        return 2
    print(f"✅ PILLOW-HÄRTUNG SELBSTTEST: {ok} Fälle grün")
    for name in hinweise:
        print(f"   · {name}")
    return 0


def main(argv: list[str] | None = None) -> int:
    import argparse  # noqa: PLC0415

    parser = argparse.ArgumentParser(
        description="Härtung gegen die ImageMath-Ganzzahlfalle (Alert Nr. 89).")
    parser.add_argument("--selftest", action="store_true", help="Selbsttest mit Gegenprobe")
    parser.add_argument("--json", action="store_true", help="Zustand als JSON")
    parser.add_argument("--probe", action="store_true",
                        help="Eichprobe im Unterprozess (mit und ohne Härtung)")
    args = parser.parse_args(argv)

    if args.selftest:
        return selbsttest()
    if pillow_version() is None:
        print("🛑 Pillow fehlt – die Härtung hat nichts zu schützen (Exit 2).")
        return 2
    if args.probe:
        bericht = {"mit": poc_lauf(True), "ohne": poc_lauf(False), "zustand": zustand()}
        print(json.dumps(bericht, ensure_ascii=False, indent=2))
        return 0 if bericht["mit"]["returncode"] == 0 else 1
    installiere()
    daten = zustand()
    if args.json:
        print(json.dumps(daten, ensure_ascii=False, indent=2))
    else:
        print(f"✅ Pillow {daten['pillow']} · Härtung aktiv: {daten['haertung_aktiv']} · "
              f"Core-Dumps aus: {daten['kerndump_aus']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
