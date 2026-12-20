# Layout-/Faktenfrische-Rückfallschutz – #1514

Stand: 15.12.2026 · Ausgangsstand: `9eb8f03e2` · Bezug: WF-9FD5, WF-54C4, #1511.

## Ausgangslage

PR #1514 wurde am 08.12.2026 als `2ddda192c` integriert. Die dortigen
Inhaltskorrekturen stehen weiterhin im aktuellen Bestand:

- KFZ-Vergleich: `cover.image` und `cover.alt` sind zitiert.
- Mietwagen: `Annahme: 7 Tage Mietdauer.` und
  `Annahme: Kilometerpauschale 0,20 € pro km.` stehen im Rechenbeispiel.
  Die Textpolitur hat lediglich normale durch geschützte Leerzeichen ersetzt.
- Der frühere beschädigte Link aus #1511 ist über den bestehenden
  Linkziel-Schutz des F4-Autopiloten abgesichert.

Ein erneutes Umschreiben von Artikeln, Entscheidungen oder Registern ist
hier weder erforderlich noch ein Nachweis neuer fachlicher Freigaben.

## Verbleibende Ursache und Reparatur

`layout_audit.py` erkannte Cover weiterhin nur an doppelt zitierten
Regex-Treffern. Gültiges einfach zitiertes oder unzitiertes YAML führte zu
zwei verschiedenen Fehlern: falscher Warnung über fehlende Metadaten und
stillem Überspringen der Prüfung von Original/Bildvarianten. Außerdem konnten
`image`/`alt` aus anderen Feldern oder dem Artikeltext als Cover durchgehen.

Beide Cover-Prüfungen verwenden jetzt dieselbe strukturierte Quelle:

- Frontmatter-Grenzen und strenger SafeLoader aus `frontmatter_wache.py`;
  keine neue Regex-/Parser-Kopie und kein unsicherer YAML-Loader.
- Nur `cover.image` und `cover.alt` zählen. Zitatstile, Kommentare,
  Blockskalare, Flow-Mappings, BOM und CRLF ändern das Ergebnis nicht.
  TOML-/JSON-Frontmatter wird ebenfalls strukturiert gelesen.
- Defektes Frontmatter und ungültige Cover-Typen sind kritisch; doppelte
  Schlüssel werden nicht still überschrieben. Keine Cover-OK-Zeile bei
  unprüfbaren Metadaten. Kein Regex-Fallback bei fehlendem PyYAML.
- Originale und zehn WebP-/AVIF-Varianten werden weiterhin geprüft.
  Source-Dateien werden unter `ROOT` gesucht, auch bei externem
  `LAYOUT_BASE_DIR`.
- Fehlende Source-Metadaten behaupten nicht mehr, dass auch das gebaute
  `og:image` fehlt. Dessen bestehende Build-Prüfung bleibt separat bestehen.
- Die bereits vorhandene hashgesperrte CI-Installation ist vor Bau/Audit
  verschoben: PyYAML steht damit auch im Push-/PR-Lauf bereit, nicht erst
  in der optionalen Auto-Heilung. Keine neue Abhängigkeit, keine Änderung
  an Berechtigungen oder Publikationsregeln.

## Nachweise

- 367 Tests aus Layout, Workflow, DOM, Frontmatter, Faktenfrische,
  Autopilot, ReDoS und GSC: erfolgreich, ein vorhandener optionaler Test
  übersprungen. Die Bestandsprüfung der Faktenfrische-Anker bleibt aktiv.
- Zehn neue Cover-Tests mit Gegenproben; zwei neue Mietwagen-Tests sichern
  den Vergleich bei normalen/geschützten Leerzeichen und `&nbsp;` sowie
  die Erkennung tatsächlich geänderter Rechenwerte. Ein neuer Workflow-Test
  sichert die Installation vor Bau und Audit.
- Gegenprobe mit unverändertem `HEAD:scripts/layout_audit.py`: zwei der
  neuen Cover-Tests liefern sechs erwartete Fehlschläge, keine
  Werkzeugfehler. Mit der Reparatur bestehen dieselben Tests.
- Cover-Quellprüfung am aktuellen Bestand: keine kritischen Befunde und
  keine Warnungen; ein Entwurf ohne Cover bleibt zulässig.
- `python scripts/abgeleitete_register.py --check`: fünf Register aktuell.
- Manifest-Wache einschließlich Selbsttest: grün.
- ReDoS-Wache einschließlich Selbsttest: grün.
- `python scripts/trigger_wache.py --check`: 106 Workflows, keine Befunde.
- `git diff --check`: grün.

## Abgrenzung: Produktionsbau aktuell nicht grün

Der Versuch mit Hugo Extended **0.168.0** aus dem vorhandenen
hashgesperrten `requirements-hugo.txt` und
`hugo --minify --cleanDestinationDir` endet im unveränderten Inhaltsbestand:

```text
ERROR Startauswahl: Ratgeber /posts/2026-08-17-privathaftpflicht-warum-sie-so-wichtig-ist-und-was-sie-kostet fehlt
```

Dieser Artikel steht seit dem automatischen Rückhalt vom 15.12.2026 auf
`draft: true` (überfällige Fachprüfung), wird aber in der redaktionellen
Startauswahl verlangt. Der vorliegende Patch ändert weder diesen Artikel
noch Startauswahl oder Hugo-Templates. Die redaktionelle Sperre wird nicht
umgangen. Ein vollständiger statischer/Browser-Audit des Produktionsbaus
ist deshalb mit diesem Ausgangsstand nicht als erfolgreich nachgewiesen;
ein abgebrochener Bau ist kein grünes Layout-Ergebnis.
