# Einstieg in Sentinel

Sentinel soll Service-Ziele und Alarmierung verantworten: Messdaten und SLOs
führen zu Alarmen, die Bereitschaft und Phoenix erreichen; Slipway soll das
Fehlerbudget für Release-Entscheidungen abfragen.

![Geplanter Sentinel-Fluss](docs/overview.svg)

## Stand und erster Schritt

Dieses Repository enthält **Entwürfe, keinen Sentinel-Code**. Es gibt hier
keinen installierbaren Dienst oder ausführbaren Schnellstart. Die im
Plattformprojekt vorhandenen Observability-Bausteine sind ein Ausgangspunkt,
keine bereits erfolgte Übernahme und kein Nachweis eines Dauerbetriebs.

1. [Vision und Abgrenzung](specs/01-vision-und-abgrenzung.md) lesen: Sentinel erkennt und benachrichtigt; Phoenix führt Incidents.
2. [Anforderungen und Akzeptanzkriterien](specs/02-anforderungen.md) prüfen, insbesondere Router, Quittung und Fehlerbudget.
3. [Schnittstellen und Ereignisse](specs/03-schnittstellen-und-ereignisse.md) und [Architektur und Meilensteine](specs/04-architektur-und-plan.md) für geplante Verträge und Abhängigkeiten lesen.

Page-Alarme sollen mit Receipt an Phoenix übergeben werden; die geplante
Budget-API soll Slipway unterstützen. Beide Integrationen sind Zielbild, nicht
als laufende Dienste in diesem Repo belegt.

## Dokumentation

[README](README.md) · [Architekturbild](docs/overview.svg) ·
[Vision](specs/01-vision-und-abgrenzung.md) ·
[Anforderungen](specs/02-anforderungen.md) ·
[Schnittstellen](specs/03-schnittstellen-und-ereignisse.md) ·
[Plan](specs/04-architektur-und-plan.md)

## Lokale Testdaten

Dieses Spezifikations-Repository hat keine Runtime, Nutzerkonten oder
authentifizierbare Oberfläche. Betriebsdaten bleiben ein Entwurfsgegenstand;
Details: [docs/local-demo.md](docs/local-demo.md).

## Engineering-Leitfaden und Agenten

- [Engineering- und Spezifikationsleitfaden](docs/engineering-guide.md)
- [Agent-Anweisungen](AGENTS.md)
- [Skills](.agents/skills/) und [Agents](.agents/agents/)
