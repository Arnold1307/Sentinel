---
name: sentinel-slo
description: "Service-Ziel (SLO) anlegen oder ändern – SLO-Datei im Sloth-Format, Zielwert, Prometheus-Abfrage, Alarmregeln, Fehlerbudget, Runbook."
---

# SLO

1. Erst klären, was Nutzer merken: Verfügbarkeit oder Dauer. Dann gute und alle Ereignisse als Abfrage formulieren.
2. Datei wie in `examples/slo/`; Abfragen nutzen den Platzhalter `{{.window}}` statt fester Zeiträume.
3. Der Zielwert kommt vom Team und liegt unter 100. Ohne Zusage als Vorschlag kennzeichnen.
4. `runbook_url` verweist auf ein vorhandenes Runbook mit erstem Handgriff.
5. `sentinel lint <datei>`, danach `sentinel rules <datei>`; die erzeugten Regeln mit `promtool check rules` prüfen, falls vorhanden.

Änderungen am Regelwerk (`STEPS` in `src/sentinel/rules.py`) gelten für alle Dienste: Faktoren gegen den Zeitraum von 28 Tagen nachrechnen und als Test festhalten.

Budget: Fehlende Messwerte ergeben „unbekannt“, nie „in Ordnung“. Slipway verlässt sich darauf.

Fertig, wenn `lint` sauber ist und jede Seite (`page`) eine Handlung im Runbook hat.
