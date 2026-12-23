# Sentinel 03: SLO-Format, Router, APIs und Ereignisse

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

## Dokumentation

[README](../README.md) · [Einführung](../INTRODUCTION.md) · [Architekturbild](../docs/overview.svg)

Status: Entwurf · 12.12.2026

## SLO-Datei (Sloth-Format, Beispiel)

```yaml
version: "prometheus/v1"
service: "speclab"
labels: { owner: "team-spec", tier: "2" }
slos:
  - name: "availability"
    objective: 99.5
    description: "Anteil erfolgreicher HTTP-Anfragen"
    sli:
      events:
        error_query: sum(rate(http_server_requests_seconds_count{service="speclab",status=~"5.."}[{{.window}}]))
        total_query: sum(rate(http_server_requests_seconds_count{service="speclab"}[{{.window}}]))
    alerting:
      name: SpeclabAvailability
      annotations: { runbook_url: "https://…/runbooks/speclab.md" }
      page_alert: { labels: { severity: page } }
      ticket_alert: { labels: { severity: ticket } }
```

## Bereitschaftsplan (Beispiel)

```yaml
team: team-plattform
timezone: Europe/Berlin
rotation: { length: 1w, handover: "MON 09:00" }
members: [anna@beispiel, ben@beispiel, cem@beispiel]
overrides:
  - { member: ben@beispiel, from: 2026-12-21, to: 2027-01-03, replaced_by: cem@beispiel }
escalation:
  - { after_min: 0,  notify: oncall }
  - { after_min: 15, notify: next_in_rotation }
  - { after_min: 30, notify: team_lead }
channels: { email: true, teams_webhook_ref: TEAMS_WEBHOOK_PLATTFORM }
```

## REST-API (Router und Budget)

| Methode und Pfad | Zweck | Zugriff |
|---|---|---|
| `POST /api/v1/alerts` | Alertmanager-Webhook (Header-Token aus File-Secret, wie heute) | Alertmanager |
| `POST /api/v1/alerts/{id}/ack` | Quittung (signierter Link oder angemeldet) | Bereitschaft |
| `GET /api/v1/oncall/{team}/now` | Wer ist zuständig | angemeldet, Phoenix |
| `GET /api/v1/error-budget/{service}` | Budget je SLO | `ops.read` (Slipway, Tidemark) |
| `GET /api/v1/slo-report?month=` | SLO-Erreichung je Dienst und Monat | `ops.read` (Tidemark) |

## Ereignisse

| Typ | Richtung | Payload |
|---|---|---|
| `alert.firing` / `alert.resolved` | produziert (Absender: Router statt Alertmanager direkt an company-mcp) | bestehendes Schema + `oncall_notified`, `escalation_level`, `runbook_url` |
| `slo.budget_exhausted` | produziert (neu) | `slo_id`, `service`, `remaining`, `window`, `burn_rate_1h` |
| `release.deployed` / `release.rolled_back` | konsumiert (Feed) | Grafana-Annotation (Deploy-Markierung) |
| `incident.opened` / `incident.resolved` | konsumiert (Feed) | Anzeige im Dashboard, Stille für Folgealarme desselben Dienstes (Inhibition) |

Weiterleitung an Phoenix: Page-Alarme sind eine **Übergabe mit Annahmepflicht** (`sdlc-kette.md` 6.1). Der Router sendet per HTTP an Phoenix (`POST /api/v1/alerts` dort) mit Outbox und erwartet `sdlc-receipt/v1`. Ticket-Alarme gehen nur in den Ereignisspeicher.

## Änderungen bei Nachbarn

- **company-mcp:** `IncidentWebhookController` und `AlertmanagerEventMapper` werden nach Übergangszeit abgeschaltet; `alert.*` kommen vom Router über `POST /api/v1/events`.
- **Phoenix:** Empfang von Page-Alarmen mit Receipt.
- **Slipway:** Fehlerbudget-Regel; Deploy-Markierung über Feed.
- **Alle Dienste:** RED-Metriken, Health-Konvention, `service`-Label.
- **Katalog:** Felder `slo`, `runbook`, `dashboard` zeigen auf Pfade im Sentinel-Repo statt `observability/…` in sdlc-plattform; `catalog-check.py` braucht dafür Pfade relativ zum Sentinel (Anpassung).
