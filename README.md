# Leitstand – Service-Ziele, Alarmierung und Bereitschaft

> Status: **Entwurf** (Specs zur Freigabe, kein Code) · Phase 10 der SDLC-Kette · Angelegt 12.12.2026 · Herkunft: WS-23, WS-02, WS-12 A-12 bis A-15 · Entscheidung: `sdlc-plattform/adr/ADR-005-phasenprojekte.md`

## In einfachen Worten

Der Leitstand beobachtet die laufenden Dienste und merkt, wenn etwas schiefgeht, bevor es viele Nutzer merken. Jeder Dienst hat messbare Service-Ziele (SLOs) als Datei. Daraus entstehen Burn-Rate-Alarme, Dashboards und ein Fehlerbudget. Ein Alarm geht an die Person, die laut Bereitschaftsplan gerade zuständig ist, und an Einsatz, der den Incident führt. Der Leitstand sagt außerdem der Rampe, ob ein Dienst gerade so viel Fehlerbudget verbraucht hat, dass nur noch Fixes ausgeliefert werden sollen.

**Beispiel:** Nach dem Deploy von `shop-backend 3.3.0` (Markierung im Dashboard) steigt die Fehlerquote. Der schnelle Burn-Rate-Alarm (Budgetverbrauch 14-fach über 1 h und 5 min) feuert. Alertmanager schickt ihn an den Bereitschafts-Router. Der schaut in `oncall/plattform.yaml` nach, wer diese Woche zuständig ist, und benachrichtigt die Person per Teams und E-Mail. Gleichzeitig eröffnet Einsatz `INC-2026-17`. Das Fehlerbudget sinkt unter 0, und Rampe blockiert weitere Feature-Releases.

## Was der Leitstand macht und was nicht

| Macht | Macht nicht |
|---|---|
| Observability-Stack als Code (OTel Collector, Prometheus, Tempo, Loki, Grafana, Alertmanager) | Incident-Ablauf, Rollen, Nachbetrachtung (Einsatz) |
| SLO als Code je Dienst, daraus Recording Rules und Multi-Window-Multi-Burn-Rate-Alarme | Business-KPIs und DORA (Pegel) |
| Standard-Dashboards, Deploy-Markierungen | Deploy und Rollback (Rampe) |
| Synthetische Prüfungen (Blackbox) | Sicherheitsüberwachung (Schild) |
| Bereitschaftsplan als Code, Alarm-Router mit Eskalation | Telefon-/SMS-Alarmierung im Eigenbau |
| Fehlerbudget-API, `slo.budget_exhausted` | |
| Runbooks je Dienst, Backup- und Wiederherstellungsprobe | |

## Stellung in der Kette

```
Rampe release.deployed ──► Leitstand (Markierung)
Dienste (OTLP) ──► Leitstand ──alert.firing──► Einsatz (Incident), company-mcp
                            ──Fehlerbudget──► Rampe
```

## Specs

| Datei | Inhalt |
|---|---|
| [specs/01-vision-und-abgrenzung.md](specs/01-vision-und-abgrenzung.md) | Problem, Ziel, Abgrenzung, Recherche |
| [specs/02-anforderungen.md](specs/02-anforderungen.md) | Anforderungen und Akzeptanzkriterien |
| [specs/03-schnittstellen-und-ereignisse.md](specs/03-schnittstellen-und-ereignisse.md) | SLO-Format, Router, APIs, Ereignisse |
| [specs/04-architektur-und-plan.md](specs/04-architektur-und-plan.md) | Aufbau, Werkzeuge, Meilensteine, Risiken |

## Geplanter Stack

Grafana LGTM-Bausteine (Prometheus, Loki, Tempo, Grafana), OpenTelemetry Collector, Alertmanager, Blackbox Exporter; Sloth-kompatibles SLO-Format; Python 3.12 für Bereitschafts-Router, Fehlerbudget-API und Regelgenerator.

## Stand

Nur Specs. Übernimmt in M1 `sdlc-plattform/observability/` vollständig (SLO-Dateien, Regeln, Dashboards, Runbooks, Alertmanager, Prober). Lokal belegt am 02.12.2026: Alertmanager → company-mcp mit File-Secrets.
