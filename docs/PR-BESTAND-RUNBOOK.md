# PR-Bestand – Runbook (offene Punkte dauerhaft schließen)

> Erster Sweep: 27.12.2026 (9 offene PRs). Dieses Runbook ist der
> Schließpfad, den die PR-Bestand-Wache (`scripts/pr_bestand_wache.py`,
> täglich) für jeden offenen PR benennt. Die Wache misst nur – sie
> merged, schließt und kommentiert nie.

## Die vier Klassen und ihre Schließpfade

| Klasse | Bedeutung | Schließpfad |
|---|---|---|
| **konflikt** | PR ist nicht sauber gegen `main` zusammensetzbar (dirty) | Inhalt gegen aktuelles `main` neu aufbauen (Cherry-Pick der einzigartigen Commits auf eine frische Branch) **oder** mit Beweis schließen, wenn der Inhalt überholt/übernommen ist. Keine Text-Merges von Hand an Messartefakten (D7). |
| **rot** | abgeschlossene Checks sind rot | Ursache je Check benennen (Annotations-API), an der Ursache heilen, Selbsttests fahren, dann erst mergen (D11). Kein „erneut laufen lassen“ ohne Änderung. |
| **laufend** | Checks laufen noch | Abwarten. Ein Merge in diesem Zustand ist ein Regelbruch (D11), auch wenn „fast alles grün“ ist. |
| **bereit** | alle Checks grün/übersprungen, zusammensetzbar | Mergbar nach D11. **Aber:** YMYL-/Artikeltext-PRs nur mit menschlicher Fachfreigabe (D13) – die Klasse sagt nichts über Freigabe. Zusatzwarnung **stale** (>14 Tage ohne Update): erst Aktualität gegen `main` prüfen, dann mergen oder schließen. |

## Die zwei Merge-Hemmschwellen (Dauerentscheidung vom 27.12.2026)

1. **Technik/Daten/Docs** (Workflows, Skripte, Templates, Datenimporte,
   Dokumentation): Agenten dürfen selbst mergen – ausschließlich nach
   vollständig grüner Prüfung **dieses** Commits (D11). Ein Rebase ist
   ein neuer Stand; die Uhr läuft neu.
2. **YMYL / Artikeltext** (Versicherung, Rente, Kredit, Steuer – und
   jede Änderung an veröffentlichtem Artikeltext, auch „nur Stempel“):
   Agenten bereiten bis zur Merge-Reife vor (Diff-Nachweis, rein
   mechanische Änderungen extra belegen) und mergen **nur** mit
   dokumentierter menschlicher Freigabe (D13). Keine Ausnahme.

## Konsolidierungs-Regeln (Sweep-Muster vom 27.12.2026)

- **Keystone zuerst:** Wenn `main` selbst rot ist, wird zuerst der
  Heilungskern als kleiner, prüfbarer PR gelandet (z. B. P6-Rückbau,
  Laufzeit-Voraussetzungen). Erst auf grünem `main` lassen sich die
  übrigen PRs überhaupt messen.
- **Ein Thema = ein PR:** Fremde, konfliktreiche Branches werden nicht
  per Update-Merge „gerettet“, sondern ihre einzigartigen Inhalte
  cherry-pickt auf eine frische Branch übernommen; das Original wird
  mit Verweis geschlossen. Große Sammel-PRs (100+ Dateien) sind kein
  Format – sie sind nicht prüfbar und nicht teilbar.
- **Überholt mit Beweis schließen:** Ein PR wird geschlossen, wenn (a)
  sein Inhalt nachweislich auf `main` oder in einem Landing-PR liegt,
  (b) seine Richtung durch eine Vertragsentscheidung überholt ist
  (z. B. Brücke vs. P6-Rückbau), oder (c) ein neuerer Stand denselben
  Vorgang vollständig ersetzt. Der Schließkommentar nennt den Beweis
  (Commits, PRs, Messungen) – kein stilles Löschen.
- **Daten-PRs** (z. B. GSC-Importe) folgen dem Tagesrhythmus: Ist ein
  neuerer Stand gelandet, ist der ältere überholt; sonst ohne
  Inhaltsprüfung mergebar (Daten, keine Aussagen).

## Was nur der Inhaber tun kann (Agenten-Grenzen)

- **Branch-Schutz-Pflichtchecks** setzen (API-403 für Agenten-Tokens) –
  z. B. den `scan`-Check aus #1747 erst als Pflicht für `main`
  eintragen, wenn er nachweislich grün gelaufen ist.
- **KRITISCH-Siegel** neu signieren (`integrity_guard.py --set-current`).
  FEST-Drift wird per `--heal` selbst-signiert; KRITISCH bleibt
  Inhaber-Entscheidung.
- **YMYL-Fachfreigabe** (D13) – siehe oben.

## Bedienung

- `python3 scripts/pr_bestand_wache.py` – Bericht nach `docs/PR-BESTAND.md`
- `python3 scripts/pr_bestand_wache.py --pruefen` – Exit 1 bei konflikt/rot/stale
- `python3 scripts/pr_bestand_wache.py --selftest` – Detektor-Test (läuft im Gate)
- `python3 -m unittest scripts.tests.test_pr_bestand_wache`
- Täglich: Workflow „PR-Bestand-Wache (täglich)“ (schreibt nur den Bericht)
