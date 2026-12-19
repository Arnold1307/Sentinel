# Sentinel: Engineering- und Spezifikationsleitfaden

## Zweck und aktueller Stand

Sentinel beschreibt Service-Ziele, Alarmierung und Bereitschaft innerhalb der SDLC-Plattform. Laut [README](../README.md) liegt hier ein Entwurf vor, keine ausführbare Monitoring- oder Alerting-Anwendung. Zielwerte und Abläufe in den Specs sind nicht automatisch produktive SLOs oder Einsatzregeln.

## Verbindliche Dokumente

Die Spezifikationen unter [`specs/`](../specs/) bilden die gemeinsame Quelle:

1. [Vision und Abgrenzung](../specs/01-vision-und-abgrenzung.md) legt Ziele und Nicht-Ziele fest.
2. [Anforderungen](../specs/02-anforderungen.md) formuliert gewünschte SLO-/Alarmierungsfunktionen.
3. [Schnittstellen und Ereignisse](../specs/03-schnittstellen-und-ereignisse.md) beschreibt Daten- und Integrationsgrenzen.
4. [Architektur und Plan](../specs/04-architektur-und-plan.md) dokumentiert Zielbild und offene Schritte.

Die [Übersichtsgrafik](overview.svg) ist eine Orientierungshilfe, keine normative Quelle.

## Änderungsablauf

1. Alle vier Specs und die [Projektübersicht](overview.svg) prüfen.
2. Metrik, Ziel, Zeitfenster, Messquelle und betroffenen Dienst eindeutig benennen, soweit durch die Anforderungen gedeckt.
3. Alarmereignisse, Zuständigkeit, Empfänger und Schnittstellen konsistent dokumentieren.
4. Keine produktiven Grenzwerte, Bereitschaftspläne, Pager-Ziele oder vorhandenen Dashboards erfinden. Datenschutz und Alarmrauschen als offene Aspekte markieren, wenn nicht entschieden.
5. Links prüfen und `git diff --check` ausführen; es gibt keine Laufzeit in diesem Spezifikations-Repository.

## Abgrenzung

Der [lokale Testumfang](local-demo.md) dokumentiert den heutigen Stand. Sentinel spezifiziert Verfügbarkeit und Reaktion; Incident-Lernen gehört in Phoenix, während Auslieferung in Slipway beschrieben wird.

