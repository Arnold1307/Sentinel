# Leitstand 01: Vision und Abgrenzung

Status: Entwurf · 12.12.2026 · Löst WS-23 ab (A-1 bis A-7); übernimmt aus WS-12 A-12 (Health), A-13 (Backup/Restore), A-14 (Bereitschaftsregel), A-15 (Aufbewahrung)

## Problem

1. **Lokal belegt, nicht betrieben.** SLOs, Regeln, Dashboards, Runbooks und der Alertmanager-Webhook sind am 02.12. lokal nachgewiesen. Es gibt keine dauerhaft laufende Instanz, keine Bereitschaft und keinen Besitzer (alle Katalogeinträge „zu benennen“).
2. **Bereitschaft ohne Werkzeug.** WS-23 verschiebt die Werkzeugwahl auf WS-10 T1. Inzwischen ist Grafana OnCall OSS seit 24.03.2026 archiviert; PagerDuty und Opsgenie sind kommerziell, Opsgenie geht in Jira Service Management auf.
3. **Eigenes SLO-Format.** `observability/scripts/slo-rules.py` erzeugt Regeln aus einem eigenen YAML. Das funktioniert, ist aber ein Sonderweg ohne Validierung durch etablierte Werkzeuge.
4. **Kein Fehlerbudget in Entscheidungen.** Das Budget ist im Dashboard sichtbar, beeinflusst aber keinen Deploy.
5. **Backups ungeprobt** (WS-12 A-13), Health/Readiness nicht überall einheitlich (A-12).
6. **Falscher Empfänger.** Alarme landen heute im Ereignisspeicher von company-mcp (`POST /api/v1/incidents/webhook`). Dort entsteht kein Incident, und company-mcp bekommt eine Aufgabe, die nicht zu seinem Zuschnitt passt.

## Ziel

Jeder Dienst hat SLOs als Code, daraus erzeugte Burn-Rate-Alarme und ein Standard-Dashboard. Jeder Alarm erreicht innerhalb von zwei Minuten die zuständige Person und Einsatz. Das Fehlerbudget steuert über Rampe die Auslieferung. Backups werden monatlich wiederhergestellt und protokolliert.

## Nutzer und Rollen

| Rolle | Tut |
|---|---|
| Betrieb / SRE | pflegt Stack, SLOs, Bereitschaftspläne, Runbooks |
| Bereitschaft (rotierend) | erhält Alarme, quittiert, eskaliert |
| Dienstbesitzer | legt SLOs fest, pflegt Runbook |
| Rampe | fragt Fehlerbudget |
| Einsatz | erhält Alarme, eröffnet Incidents |

## Abgrenzung

| Nachbar | Grenze |
|---|---|
| Einsatz | Leitstand **erkennt und benachrichtigt**. Einsatz **führt** den Incident (Schwere, Rollen, Zeitleiste, Nachbetrachtung). Quittieren eines Alarms ≠ Incident eröffnen. |
| Rampe | Rampe prüft direkt nach dem Deploy (Health, Smoke im Prüffenster). Leitstand überwacht dauerhaft. Leitstand löst keinen Rollback aus; er meldet, Rampe oder Mensch entscheidet. |
| Pegel | DORA und Wirkung sind Pegel. SLO-Erreichung je Monat liefert Leitstand als Zahl an Pegel. |
| company-mcp | bleibt Ereignisspeicher. Der Webhook zieht zu Einsatz um; `alert.*` werden weiterhin im Ereignisspeicher gespeichert (Einsatz bzw. Router sendet). |
| sdlc-plattform | Golden Path nutzt den Leitstand-Stack (Compose), besitzt ihn aber nicht mehr. |

## Recherche: Stand der Praxis

| Praxis / Werkzeug | Erkenntnis | Übernahme |
|---|---|---|
| Google SRE Workbook, Kap. 5 | Multi-Window-Multi-Burn-Rate (z. B. 14,4× über 1 h/5 min → Page; 6× über 6 h/30 min → Page; 1× über 3 d/6 h → Ticket) | Ja, Standard |
| Sloth | gepflegt, erzeugt Recording Rules und MWMB-Alarme aus kurzer Spec, `validate` für CI, OpenSLO-Unterstützung | **Format übernehmen**, Generator einbinden; eigenes `slo-rules.py` ablösen |
| Pyrra | UI für SLOs (v0.10.x), feuert selbst keine Alarme | Option für SLO-Übersicht; Grafana-Dashboards reichen in M1 |
| OpenSLO | Spec v1alpha, Status unklar | nicht als Primärformat |
| Grafana OnCall OSS | archiviert 24.03.2026, keine SMS/Voice/Push ohne Cloud | **nicht verwenden** |
| Alertmanager | Routing, Gruppierung, Stille, Inhibition – ausgereift | Ja, als einziger Alarm-Router; Bereitschaftsauflösung über eigenen kleinen Webhook-Empfänger |
| Blackbox Exporter | Standard für synthetische HTTP-Prüfungen | ersetzt eigenen `probe.py` (dieser bleibt für fachliche Prüfungen) |

Quellen: [Google SRE Workbook – Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/), [Sloth](https://github.com/slok/sloth), [Sloth/Pyrra im Vergleich](https://computingforgeeks.com/slo-sloth-pyrra-prometheus-burn-rate-alerts/), [Grafana OnCall Repo (archiviert)](https://github.com/grafana/oncall), [Grafana OnCall OSS Hinweis](https://grafana.com/docs/oncall/latest/set-up/open-source/), [incident.io – Open-Source-Alternativen 2026](https://incident.io/blog/best-open-source-pagerduty-alternatives-2026).

## Nicht-Ziele

- Keine eigene Telefon-/SMS-Alarmierung. Wird sie nötig, wird ein Anbieter angebunden (Entscheidung im ADR, M3).
- Keine Business-KPIs, keine DORA-Auswertung.
- Kein APM-Produkt; OpenTelemetry mit dem LGTM-Stack genügt.
