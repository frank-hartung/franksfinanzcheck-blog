# Freigabe- und Abnahmeprotokoll: Externer Taktgeber

**Einziger gültiger Beleg für die Inbetriebnahme.** Ohne ausgefülltes Protokoll
gilt der Taktgeber als **nicht freigegeben** – unabhängig davon, was im Chat,
in einem Issue oder in einer Erfolgsmeldung steht. Die technische Verfassung
steht in [`README.md`](README.md); dieses Blatt ist die *Entscheidung* mit
Datum, Person und Nachweisen.

Repo: `frank-hartung/franksfinanzcheck-blog` · Issue: #1515 ·
Worker: `blog-automation-takt` · Zielbranch: `main`

---

## 0. Verfassung vor dem Deploy (maschinell, offline)

- [ ] `python3 scripts/automation_takt_wache.py --selftest` → grün
- [ ] `python3 scripts/automation_takt_wache.py --pruefe` → grün
      (Allowlist, Beobachtungsstandard, DO-Cooldown, Cron, `workers_dev = false`)
- [ ] Wrangler-Dry-Run grün, `DISPATCH_ENABLED ("false")` sichtbar:

  ```sh
  WRANGLER_SEND_METRICS=false tools/wrangler/node_modules/.bin/wrangler deploy \
    --config cloudflare/automation-takt/wrangler.toml --dry-run
  ```
- [ ] Commit-SHA des Deploy-Stands: `____________________`

## 1. Beobachtung freigeben (lesend)

- [ ] Cloudflare-Konto: Tarif und Durable-Object-/Cron-Kontingent geprüft
- [ ] Healthchecks.io: dedizierter Check, 20 Minuten Intervall, Toleranz ≥ 40 Minuten,
      verifizierter Alarmempfänger · Check-ID/URL-Nick: `____________________`
- [ ] Deploy mit `DISPATCH_ENABLED = "false"` ausgeführt (Operator, autorisierte Umgebung)
- [ ] Secret `GITHUB_TOKEN` (Fine-grained, **Actions: Read**, genau dieses Repo) interaktiv gesetzt
- [ ] Secret `HEALTHCHECKS_URL` (`https://hc-ping.com/<UUID>`) interaktiv gesetzt
- [ ] `python3 scripts/automation_takt_wache.py --preflight --json` → `phase: beobachtung`,
      beide Workflows `active`, Token liest das Repo
- [ ] Worker-Version / Deploy-Zeitpunkt (UTC): `____________________`

## 2. Beobachtung abnehmen (mindestens zwei Cron-Ticks)

| Tick (UTC) | Worker-Version | Logmodus | `dispatch-kandidat` sichtbar | Healthchecks-Ping | geprüft von |
|---|---|---|---|---|---|
| `__________` | `__________` | `beobachtung` | ja / nein | ja / nein | `__________` |
| `__________` | `__________` | `beobachtung` | ja / nein | ja / nein | `__________` |

- [ ] GitHub-Laufbuch gegen die Ticks abgeglichen (kein Worker-Dispatch im Beobachtungsmodus)
- [ ] Alarmtest: Check ohne Pings über Intervall + Toleranz laufen gelassen,
      Zustellung dokumentiert, Rückkehr zu erfolgreichen Pings geprüft
- [ ] Feststellung: Der Ping beweist **nicht** den Erfolg der GitHub-Läufe;
      fehlende/hängende/rote Läufe werden separat überwacht

## 3. Schreibphase gesondert freigeben

- [ ] Vorherige Abnahme (Abschnitt 2) unterschrieben: Datum `__________`, Person `__________`
- [ ] Token auf **Actions: Read and write** für genau dieses Repo erweitert
- [ ] `DISPATCH_ENABLED = "true"` im autorisierten Deploy eingetragen und deployed
- [ ] Zeitlich begrenzter Wiederanlauftest mit Rufbereitschaft vereinbart
- [ ] Test-Dispatch nur bei nachgewiesener Funkstille (natürlicher Ausfall oder
      getrennte Testumgebung); produktive Wachen wurden **nicht** deaktiviert
- [ ] `dispatch-angenommen` mit GitHub-Run-ID `__________`, Branch `main`,
      Input (`takt: triage` beim Watchdog) und Abschluss `completed` abgeglichen
- [ ] Im 40-Minuten-Cooldown-Fenster kein weiterer Worker-Dispatch
- [ ] Publikationsgates (Quote, Gnadenfristen, Qualitätsgates) unverändert grün

## 4. Dauerbetrieb entscheiden

- [ ] Worker-Version, Deploy-Zeitpunkt, Alarmzustellung und GitHub-Run-Links dokumentiert
- [ ] Verantwortliche Person: `____________________`
- [ ] Token-Typ und Ablauf: `____________________`
- [ ] Entscheidung: ☐ Dauerbetrieb freigegeben · ☐ zurück in Beobachtung · ☐ Rollback
- [ ] Rollback-Zeitpunkt (falls zutreffend): `__________`;
      Schreibtoken auf **Actions: Read** zurückgestuft: ☐

---

**Freigabe (Beobachtung):** Datum `__________` · Person `__________` · Unterschrift `__________`

**Freigabe (Schreibphase/Dauerbetrieb):** Datum `__________` · Person `__________` · Unterschrift `__________`

*Gültigkeitsregel: Fehlende Evidenz oder ein Fehler im Test bedeutet zurück in
Beobachtung, kein aktiver Dauerbetrieb. Ein Deploy stoppt keinen bereits
angenommenen GitHub-Run – im Zweifel zuerst den Schreibtoken widerrufen.*
