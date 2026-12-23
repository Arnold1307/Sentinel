# Sentinel 02: Anforderungen und Akzeptanzkriterien

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

## Dokumentation

[README](../README.md) · [Einführung](../INTRODUCTION.md) · [Architekturbild](../docs/overview.svg)

Status: Entwurf · 12.12.2026

## Anforderungen

- **A-1 SLO als Code.** Je Dienst `slo/<dienst>.yaml` im Sloth-Format (`prometheus/v1`) mit mindestens zwei Zielen über 28 Tage: Verfügbarkeit (Startwert 99,5 %) und Latenz (Anteil Anfragen unter dienstspezifischer Schwelle, Startwert 99 %). Bestehende Dateien aus `sdlc-plattform/observability/slo/` werden umgeschrieben. `sloth validate` läuft in der Foundry-Pipeline.
- **A-2 Regeln erzeugt.** Recording Rules und Alarme werden aus den SLO-Dateien erzeugt (Sloth), nicht von Hand geschrieben. Alarmstufen: schnell (Page), langsam (Page), sehr langsam (Ticket), nach Google SRE Workbook. Zusätzliche feste Regeln je Dienst: nicht erreichbar (Blackbox, 2 min), Gateway-Budget > 80 % (`budget.warning`).
- **A-3 Standardmetriken.** Alle Dienste liefern RED-Metriken nach `sdlc-contracts/docs/observability-java.md` (Java) und demselben Namensschema für Python/Node. Sentinel prüft das mit `sentinel lint-metrics <url>` gegen `/actuator/prometheus` bzw. `/metrics`.
- **A-4 Dashboards.** Ein generiertes Standard-Dashboard je Dienst (RED, SLO, Fehlerbudget, Burn-Rate, Deploy-Markierungen aus `release.deployed`, offene Incidents aus Phoenix). Dashboards als JSON im Repo, Grafana-Provisionierung.
- **A-5 Bereitschaftsplan als Code.** `oncall/<team>.yaml`: Mitglieder (Portcullis-Identität), Rotation (wöchentlich, Übergabezeit), Ausnahmen (Urlaub), Eskalationsstufen (Stufe 1 nach 0 min, Stufe 2 nach 15 min ohne Quittung, Stufe 3 Teamleitung nach 30 min). Zuordnung Dienst → Team im Katalog (`owner`).
- **A-6 Bereitschafts-Router.** Alertmanager sendet an den Router (`POST /api/v1/alerts`). Der Router löst die aktuell zuständige Person auf, benachrichtigt über konfigurierte Kanäle (E-Mail, Teams-/Matrix-Webhook), nimmt Quittungen an (Link in der Nachricht, `POST /api/v1/alerts/{id}/ack`), eskaliert ohne Quittung und leitet jeden Page-Alarm an Phoenix weiter (Übergabe mit Receipt). `alert.firing`/`alert.resolved` gehen an company-mcp.
- **A-7 Fehlerbudget-API.** `GET /api/v1/error-budget/{service}` liefert je SLO verbleibendes Budget (Anteil), Burn-Rate 1 h/6 h und Status `ok`/`warn` (< 25 %)/`exhausted` (≤ 0). Sinkt ein Budget auf ≤ 0, entsteht `slo.budget_exhausted` (einmal je Fenster und SLO).
- **A-8 Synthetische Prüfung.** Blackbox Exporter prüft je Dienst Health und einen fachlichen Endpunkt minütlich, unabhängig von Nutzerlast. Fachliche Mehrschritt-Prüfungen bleiben in `probe.py`.
- **A-9 Runbooks.** Je Dienst `runbooks/<dienst>.md` nach Vorlage: Besitzer, Team, Dashboards, häufige Alarme mit Erstmaßnahmen, Rollback-Befehl (Slipway), Kontakte. Jeder Alarm trägt die Annotation `runbook_url`; `sentinel lint-rules` prüft das.
- **A-10 Backup und Wiederherstellung.** Tägliche PostgreSQL-Sicherung je Dienst (pgBackRest oder `pg_dump` mit Aufbewahrung 14 Tage/12 Monate), monatliche automatisierte Wiederherstellungsprobe in eine Wegwerf-Instanz mit Protokoll (Dauer, Datenstand, Prüfabfrage). Eine ausgefallene Probe erzeugt einen Ticket-Alarm.
- **A-11 Health-Konvention.** Alle Dienste bieten Liveness und Readiness (`/actuator/health/liveness|readiness` bzw. `/healthz`, `/readyz`). `sentinel lint-health` prüft das in der Slipway-Richtlinie für `production`.
- **A-12 Aufbewahrung.** Metriken 30 Tage roh/13 Monate verdichtet, Logs 30 Tage, Traces 7 Tage; je Dienst dokumentierte Datenaufbewahrung (WS-12 A-15), personenbezogene Daten in Logs verboten (Lint auf Log-Muster im Collector, z. B. E-Mail-Maskierung).

## Akzeptanzkriterien

### AK-1
- **Gegeben** ein Dienst mit `slo/<dienst>.yaml`
- **Wenn** die Regeln erzeugt werden
- **Dann** gibt es je Ziel einen schnellen und einen langsamen Page-Alarm und einen Ticket-Alarm, und `sloth validate` ist grün

### AK-2
- **Gegeben** der Sentinel-Stack und der Golden-Path-Stack laufen
- **Wenn** ein Dienst gestoppt wird
- **Dann** feuert innerhalb von zwei Minuten „nicht erreichbar“, die laut Plan zuständige Person erhält eine Nachricht, und Phoenix bestätigt die Übergabe mit `accepted`
- **Kritisch** ja

### AK-3
- **Gegeben** ein Page-Alarm ohne Quittung
- **Wenn** 15 Minuten vergehen
- **Dann** benachrichtigt der Router Stufe 2 und vermerkt die Eskalation

### AK-4
- **Gegeben** ein SLO mit aufgebrauchtem Budget
- **Wenn** Slipway `GET /error-budget/{service}` abfragt
- **Dann** ist der Status `exhausted`, und es existiert genau ein `slo.budget_exhausted` für dieses Fenster
- **Kritisch** ja

### AK-5
- **Gegeben** ein `release.deployed` für `staging`
- **Wenn** das Dashboard des Dienstes geöffnet wird
- **Dann** zeigt es den Deploy als Markierung mit Version (WS-23 AK-3)

### AK-6
- **Gegeben** die monatliche Wiederherstellungsprobe
- **Wenn** sie läuft
- **Dann** startet eine Wegwerf-Instanz mit den Daten der letzten Sicherung, die Prüfabfrage liefert Datensätze, und das Protokoll nennt Dauer und Datenstand (WS-12 AK-4)

### AK-7
- **Gegeben** eine Alarmregel ohne `runbook_url`
- **Wenn** `sentinel lint-rules` läuft
- **Dann** schlägt die Prüfung fehl
