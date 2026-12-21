# INCIDENT 21.12.2026 – WF-AFEB: Warum „Lauf-Ergebnis durchreichen" seit dem 23.11. rot ist

> **Vorgang:** WF-AFEB / Issue #1350 („🔧 Wartung · Technik · Vorgang WF-AFEB")
> **Workflow:** „Release-Scorecard (Produktionswahrheit)", Job „Live-Bestand
> messen, versiegeln, melden", letzter Schritt „Lauf-Ergebnis durchreichen"
> **Letzter roter Lauf:** 50804817506 (21.12.2026, 12:52:40Z, `schedule`, Branch `main`)
> **Letzter grüner Lauf:** 40311699596, 26.10.2026 10:59:52Z (13 von 100 Läufen grün, keiner
> nach dem 26.10.)

## Kurzfassung

Der rote Schritt ist **kein Fehler des Schritts**. „Lauf-Ergebnis durchreichen"
ist der fail-closed Weitermelder des Workflows: Er feuert, sobald ein
vorgelagerter Schritt `failure` meldet, und schreibt dann
`::error::Release-Scorecard rot`. Die vorgelagerte Messung („Release-Scorecard
über den Live-Bestand", Schritt 12) ist in der Jobs-API **`success`** – sie
misst korrekt und meldet über den Exit-Code der Scorecard, dass der Bestand
nicht freigabereif ist.

Kein abgelaufener Schlüssel, kein Token, kein Live-Seiten-Defekt, kein Commit
vom 23.11.2026. Die drei Alarmanweisungs-Hypothesen (Secret, Produktionswahrheit
auf der Live-Site, Commit) treffen **nicht** zu:

| Hypothese | Prüfung | Ergebnis |
|---|---|---|
| abgelaufenes Secret/Token (401/403) | Schritt-Annotationen aller vorgelagerten Schritte, Auth-Klasse in `git_sync.sh` | nein – kein Auth-Fehler, kein 401/403 in irgendeinem Lauf |
| Live-Seite/URL/Schwelle defekt | Scorecard-Schritt = `success`, `tool_fehler` im Siegel leer | nein – die Messung selbst ist fehlerfrei |
| Commit um den 23.11.2026 | Scorecard-Historie seit 26.10. rot; Eröffnung des Issues = Datum der Alerting-Blindstellen-Heilung (23.11.), nicht des Defekts | nein |

## Die Ursache: 49 blockierte Live-Artikel

Siegel `data/release_scorecard_state.json` (21.12.2026, 19:26:03Z):

| Check | Wirkung | Artikel |
|---|---|---|
| `F4-fachbefund` | blockiert | 47 |
| `F1-faktenfrische` | blockiert | 4 |
| `T1w-zeichenlaenge-optimum` | Warnung | 4 |

`scripts/release_scorecard.py` liefert Exit 1, sobald ein Artikel im Scope
`blockiert` oder `nicht beweisbar` ist. Das ist der dokumentierte
Exit-Code-Vertrag (0 freigabereif · 1 blockiert · 2 Werkzeugfehler) und **nicht
abzuschwächen**: Ein grüner Haken bei blockiertem Bestand wäre die
Scheingrün-Klasse, gegen die die Scorecard gebaut wurde.

Damit lautet die echte Frage nicht „warum ist der Schritt rot?", sondern
**„warum schließt die Maschine die 49 Blocker nicht?"** – und dafür gab es
zwei belegte Ursachen.

## Ursache 1: Der Faktenfrische-Lauf verlor seinen Tagesertrag beim Push

Der Job, der F1 und F4 abarbeitet („Faktenfrische (Bestand)"), endet seit
Anfang Dezember fast täglich rot – **nicht** wegen der Recherche, sondern am
Ende:

* **21.12.2026, Run 50798499224** (Annotation des Jobs):
  `git_sync.sh: Autostash konnte nach dem Rebase nicht wieder eingesetzt
  werden … Kein Push.`
* **20.12.2026, Run 50612830057**:
  `git_sync.sh: Rebase-Konflikt … Betroffen: BEFUND-AKTE.md
  F4-ENTSCHEIDUNGSVORLAGE.md data/faktenfrische_befunde_state.json
  data/faktenfrische_queue.json … Kein Push.`

Beide Male war die Arbeit **fertig** (Recherche, Fachprüfung, frischer
`faktencheck`, F4-Autopilot) und wurde nicht nach `main` geschrieben. Am
nächsten Tag mass die Scorecard denselben alten Stand – und blieb rot. Der
Konfliktfall ist mit #1625 (20.12.2026, Struktur-Merge für Queue/Entscheidungen
+ Projektionen folgen ihrer Quelle) bereits geheilt; der **Autostash-Fall war
es nicht**.

### Reparatur (in diesem Commit)

`git rebase --autostash` stasht **jede** ungetrackte Änderung im Baum, auch
solche, die mit dem Commit nichts zu tun haben. Kollidiert das Wiedereinsetzen,
ist der Rebase trotzdem fertig – der Commit steht korrekt auf dem frischen
Stand, nur die Reständer passen nicht mehr. Git 2.39 (CI: ubuntu-24.04) meldet
das mit **Exit 0** und hinterlässt Konfliktmarker im Baum; andere Fassungen
melden Exit ≠ 0. Beide Wege endeten im Stillstand.

`scripts/git_sync.sh` erkennt jetzt beide Formen
(`Applying autostash resulted in conflicts`), setzt den Baum auf `HEAD` zurück,
lässt die Reständer **beweisbar im Stash** (`git stash list`) und pusht den
Auftrag. Fail-closed: Ohne Stash-Eintrag bleibt es beim harten Stopp – dann ist
der Rest nicht gesichert. Regressionstest:
`scripts/tests/test_git_sync.py::AutostashRestTests` (fällt ohne die Heilung
um: der Baum blieb mit Konfliktmarkern liegen).

## Ursache 2: Das Budget verhungerte an Seiten, die der Lauf nicht schreiben darf

Der Faktenfrische-Lauf vergibt sein Tagesbudget nach Frist (Earliest Deadline
First), nimmt aber **keine Rücksicht darauf, ob er die Seite überhaupt
schreiben darf**. Zwei Klassen stehen dabei systematisch vorn und liefern
nichts:

* **bytegebundene Reserve-Entwürfe** (#900/#1230) – im Korpus-Lauf tabu, weil
  ihre Bytes erst die Reserve-Kette neu zertifiziert (6 Seiten am 21.12.);
* **versiegelte YMYL-Freigaben** (#826) – „Faktenfrische schreibt nicht, den
  Takt gibt der Review-Termin vor" (9 Seiten am 21.12.).

Messung am 21.12.2026 (Bestand 177, `Budget 22`, Deckung 516 %):

```
fällig 22 · Vorlauf 18 · Holds 5 · Budget 22
davon nicht arbeitsbar: 15  (6 Reserve-Entwürfe, 9 versiegelte Freigaben)
Reihenfolge der Fälligen (Position → Seite):
  … 17 Waschmaschine beladen …   ← F1-Blocker
    18 Frugalismus-Alltagsfehler ← F1-Blocker
    19 5 einfache Frugalismus-Tricks ← F1-Blocker
    20 50-30-20-Regel            ← F1-Blocker
```

Die vier Seiten, die die Scorecard als `F1-faktenfrische` blockieren (Frist
20./21.12.), standen **am Ende** der Fristenordnung – hinter fünf
Hold-Rettungsplätzen und fünfzehn Seiten, die dieser Lauf nie schreibt. Bei
einem Budget von 22 kamen sie deshalb nie zum Zug; die Historie
(`data/faktenfrische_history.jsonl`) führt seit dem 01.12.2026 **keinen
einzigen** Lauf über sie. Ein Bestand, der nach Frist arbeitet, verhungert am
Ende, wenn der Kopf der Schlange aus Seiten besteht, die niemand arbeiten darf.

### Reparatur (in diesem Commit)

`scripts/faktenfrische.py` hat jetzt `nicht_arbeitsbar(art)`: Seiten, die
dieser Lauf beweisbar nicht schreiben wird (Siegel, bytegebundener
Reserve-Entwurf), bleiben in `kandidaten` – sie gehören in Report und
Deckungsrechnung –, belegen aber **kein Budget** mehr. Der Lauf nennt sie
einzeln (`⏸ kein Budget: …`) und zählt sie in der Kopfzeile. Mit der Heilung
liegen alle vier F1-Blocker im Budget (Positionen 14–17). Fail-closed: Ohne
positiven Beweis (lesbare Datei, echtes Siegel, eindeutig bytegebundener
Entwurf) wird nichts übersprungen.

## Was ausdrücklich NICHT getan wurde

* kein Intervall gesenkt, keine Schwelle verschoben, keine `ausnahme` in
  `data/release_scorecard.yaml`;
* keine Messregel verdoppelt – die Auswahl liest weiterhin `faelligkeit()`
  (C19), der Siegel-Takt kommt aus `publish_gate._versiegelter_review_takt`;
* der letzte Workflow-Schritt bleibt der fail-closed Weitermelder. Er wird
  grün, wenn der Bestand freigabereif ist – nicht, weil er den Fehler
  verschluckt.

## Offen (nicht in diesem Commit)

1. **F4-Bestand (47 Live-Artikel, 591 offene Fachbefunde auf 111 Seiten).**
   Der KI-Autopilot schließt derzeit rund 30 Befunde je Lauf
   (`data/f4_autopilot_state.json`: `erledigt 28`, `geprüft 593`,
   `artikel_geaendert 1`), ein Teil der Korrekturen wird verworfen
   („alt kommt 0× vor", „Zahl steht unverändert"). Das ist ein
   Redaktions-/Durchsatz-Thema, kein Werkzeugfehler – und **die verbleibende
   Ursache für Rot** nach diesem Commit.
2. **Exit 4 „KI-Fachprüfung unvollständig"** in 5 von 8 untersuchten
   Faktenfrische-Läufen (16./17./19./20./21.12.). Die Seiten bleiben dann
   unverändert in der Queue; die Ursache liegt in der Anbieterkette, nicht in
   der Auswahl. Eigener Vorgang.

## Beweisführung (wie geprüft wurde)

Job-Logs und Artefakte sind aus dem Agenten-Kontext **nicht** abrufbar
(`results-receiver.actions.githubusercontent.com` / `productionresultssa14.blob…`
liefern `EOF`). Die Befunde stammen deshalb aus Quellen, die ohne Blob-Host
lesbar sind:

* **Check-Run-Annotationen** der Jobs (`/commits/<sha>/check-runs/<id>/annotations`)
  – dort stehen die Fehlertexte der Schritte („Release-Scorecard rot …",
  „Autostash …", „Exit 4 …", die Konflikt-Dateiliste);
* **Jobs-API** (`/actions/runs/<id>/jobs`) für die Schritt-Ergebnisse;
* **Siegel, Historie, Queue, Historie des Bestands** im Repository
  (`data/release_scorecard_state.json`, `…_history.jsonl`,
  `data/faktenfrische_queue.json`, `data/faktenfrische_history.jsonl`);
* **Nachrechnung** der Auswahl mit den echten Modulfunktionen
  (`faktenfrische.arbeitsvorrat`, `faelligkeit`, `budget_fuer_lauf`,
  `edf_schluessel`) gegen den Bestand vom 21.12.2026.


## Verifikation im echten Lauf (21.12.2026, Run 50889001998)

Der Branch-Stand wurde über `workflow_dispatch` auf
`arena/50fee566-franksfinanzcheck-blog` gefahren (Run
[50889001998](https://github.com/frank-hartung/franksfinanzcheck-blog/actions/runs/50889001998)):

| Prüfung | vorher (Run 50798499224) | nachher (50889001998) |
|---|---|---|
| Schritt „Belege & Dossiers committen" | `failure` (Autostash, „Kein Push") | **`success`** – Commit `e37b5c5` liegt auf dem Branch |
| Budgetplätze an nicht schreibbaren Seiten | 15 von 22 | **0** |
| Seiten mit frischem `faktencheck` im Lauf | 6 | **20** |
| Seiten „unangetastet" (Siegel/Reserve) | 14 | **0** |
| F1-Blocker der Scorecard | 4 | **2** (`5 einfache Frugalismus-Tricks` und `50-30-20-Regel` sind auf 21.12. aufgefrischt) |

Die zwei verbliebenen F1-Seiten (`Waschmaschine beladen`,
`Frugalismus-Alltagsfehler`) liefen im 20:14-Lauf mit **ohne jede Änderung** –
genau der Fall hinter `Exit 4 „KI-Fachprüfung unvollständig"` (offener Punkt,
Anbieterkette). Sie sind damit nicht mehr ausgehungert, sondern warten auf eine
vollständige Fachprüfung; der nächste Lauf nimmt sie erneut in die Auswahl.
