# Sentinel 04: Architektur und Umsetzungsplan

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

## Dokumentation

[README](../README.md) · [Einführung](../INTRODUCTION.md) · [Architekturbild](../docs/overview.svg)

Status: Entwurf · 12.12.2026

## Bauen oder einbinden

| Baustein | Entscheidung |
|---|---|
| Metriken, Logs, Traces, Dashboards | Prometheus, Loki, Tempo, Grafana, OTel Collector (vorhanden, übernehmen) |
| SLO-Regeln | **Sloth** einbinden; `slo-rules.py` ablösen, nachdem die erzeugten Regeln gleichwertig sind (Vergleichstest) |
| Alarm-Routing | Alertmanager (vorhanden) |
| Bereitschaft | **eigener kleiner Router** (Plan auflösen, benachrichtigen, quittieren, eskalieren). Begründung: Grafana OnCall OSS archiviert, kommerzielle Dienste außer Haus. Grenze: keine Telefonie, keine App |
| Synthetische Prüfung | Blackbox Exporter; `probe.py` nur für fachliche Abläufe |
| Backup | pgBackRest (wenn VM-Betrieb) bzw. `pg_dump`-Job; Wiederherstellungsprobe als Skript |
| Langzeit-Metriken | Prometheus-Retention in M1; Mimir/Thanos erst bei Bedarf |

## Aufbau

```
sentinel/
  stack/                # compose.yml, otel-collector.yaml, prometheus.yml, tempo.yaml, loki.yaml, alertmanager/
  slo/                  # <dienst>.yaml (Sloth)
  rules/generated/      # von Sloth erzeugt, nicht von Hand
  rules/static/         # Erreichbarkeit, Budget-Warnung
  dashboards/           # generiert + Vorlagen
  runbooks/
  oncall/               # Pläne je Team
  backup/               # Jobs und Wiederherstellungsprobe
  src/sentinel/        # Python: router (FastAPI), error_budget, lint (metrics, rules, health), dashboards
  tests/
```

## Übernahme aus sdlc-plattform

| Quelle | Ziel | Hinweis |
|---|---|---|
| `observability/compose*.yml`, Konfigurationen | `stack/` | Golden Path bindet `stack/compose.yml` ein |
| `observability/slo/*.yaml` | `slo/` | umschreiben ins Sloth-Format |
| `observability/alerting/rules` | `rules/` | Vergleich alt/neu als Test |
| `observability/dashboards`, `runbooks` | gleichnamig | Katalogpfade anpassen |
| `observability/scripts/probe.py`, `slo-rules.py` | `src/sentinel/` | `slo-rules.py` nur bis Sloth-Abnahme |
| `observability/NACHWEIS.md` | `docs/` | historischer Nachweis 02.12. |

## Meilensteine

| M | Inhalt | Fertig, wenn |
|---|---|---|
| M0 | Specs frei, Übernahme der Dateien, Golden Path zeigt auf Sentinel | Golden-Path-Lauf mit `--check-trace` grün wie am 02.12. |
| M1 | Sloth-Format, erzeugte Regeln, Runbook-Lint, Blackbox, Dashboards generiert | AK-1, AK-5, AK-7 grün |
| M2 | Router mit Plan, Quittung, Eskalation, Übergabe an Phoenix; Fehlerbudget-API | AK-2, AK-3, AK-4 grün |
| M3 | Dauerhaft laufende Instanz (Server aus Slipway M2), Backup und Probe, Besitzer im Katalog | AK-6 grün; erste Bereitschaftswoche mit echtem Plan |

## Abhängigkeiten

- Phoenix M1 (Empfang mit Receipt) für AK-2; bis dahin geht der Router zusätzlich an company-mcp wie heute.
- Slipway (Server, `release.deployed` echt) für M3.
- Portcullis: Identitäten für Pläne, Webhook-Geheimnisse.
- Katalog: Besitzer je Dienst benennen (offen seit 13.11.).

## Risiken

| Risiko | Gegenmaßnahme |
|---|---|
| Alarmflut | Nur Burn-Rate und Erreichbarkeit pagen, alles andere Ticket/Dashboard (WS-23) |
| Router fällt aus → niemand wird alarmiert | Alertmanager zusätzlich mit E-Mail-Empfänger als Rückfall; Totmannschalter-Alarm (Watchdog) an externe E-Mail |
| Kein Telefon nachts | bewusst; bei echtem 24/7-Bedarf Anbieter per ADR |
| Lokal ≠ Betrieb | M3 erst mit dauerhafter Instanz abgeschlossen |
