# minimatch: mergeRows-Regression (#82)

## Befund und Maßnahme

[GHSA-cf2h-pxjq-68xw](https://github.com/advisories/GHSA-cf2h-pxjq-68xw) / CVE-2026-140008 betrifft minimatch 11.0.0 bis einschließlich 11.0.6. Lange, ungecachete Wildcard-Muster verursachen quadratische Arbeit beim Kompilieren und können den Event-Loop blockieren. Der [Upstream-Fix](https://github.com/isaacs/minimatch/commit/8a26917fa43e2b865dd6017f7acf6ac2fd5190cd) ist ab 11.0.7 enthalten.

Das Lockfile enthielt bereits 11.0.10; es war für dieses Advisory nicht verwundbar. Der bisherige Override und der Offline-Vertrag erlaubten aber einen Rückfall auf 11.0.1–11.0.6. Beide fordern jetzt mindestens 11.0.7; der vorherige Schutz gegen GHSA-g3hv-75wg-m249 bleibt erhalten. Auch der glob-Override entspricht jetzt dem bereits bestehenden Vertragsboden 14.0.6. Die A9-Wache prüft neben aufgelösten Versionen auch vorhandene direkte Overrides gegen den Vertragsboden; die Selbstheilungs-Verdrahtung fordert Boden und beide minimatch-Advisories. Die Eichprobe prüft 11.0.6 gegen 11.0.7, Tests prüfen weitere Grenzen und schwache Overrides.

## Nachweis und Grenzen

- `npm ci --ignore-scripts --no-audit --no-fund` erfolgreich; `npm ls minimatch glob --all` zeigt glob 15.0.0 und minimatch 11.0.10.
- Offline-Wache und Selbstheilungs-Selbsttest sowie 71 Vertragstests erfolgreich. Diese Tests und die existierenden Workflow-Gates schützen künftige Änderungen; sie ersetzen keinen laufenden Advisory-Audit.
- Lokale Stichprobe mit installiertem 11.0.10, Node 22: 16.000 Wildcard-Segmente in 13,9 ms; 16 Brace-Zweige mit jeweils 8.000 Segmenten in 72,7 ms. Einzelmessungen sind umgebungsabhängig und keine universelle Laufzeitgarantie. Muster aus untrusted Quellen sollten weiterhin in Länge und Expansion begrenzt werden.
- Kein neuer Heilungsbeleg in der SHA-256-Kette: Der Bestand war vor dieser Änderung bereits auf 11.0.10, daher wurde keine tatsächliche Paket-Heilung oder vollständige Online-Nachmessung vorgetäuscht. Der Lockfile-Inhalt blieb unverändert. Der Zustand des GitHub-Dependabot-Alerts konnte wegen fehlender Berechtigung zur Alert-API nicht verifiziert werden.
