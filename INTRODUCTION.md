# Einstieg in Sentinel

Ein aufgebrauchtes Fehlerbudget stoppt das nächste Release, nicht nur eine Kurve im Dashboard.

1. Die Demo starten: `python demo/run_demo.py`. Sie zeigt den guten und den schlechten Fall.
2. Das Werkzeug auf ein eigenes Repo loslassen: `sentinel lint slo/shop.yaml`.
3. Bei Interesse in die CI nehmen, siehe [README](README.md#in-github-actions).

Was Sentinel nicht kann, steht im [README unter Grenzen](README.md#grenzen).

## Aufbau

Code in `src/sentinel/`, Tests in `tests/`:

- `budget.py`: Wie viel Fehlerbudget ist übrig? Antwort für Slipway und für Menschen.
- `cli.py`: Betriebsziele als Code. Exit-Codes: 0 in Ordnung, 1 Befund, 2 Fehler.
- `events.py`: Ereignisse im Umschlag sdlc-event/v1. Werkzeuge schreiben JSON-Zeilen; gesendet wird getrennt.
- `oncall.py`: Bereitschaftsplan als Datei: Wer ist jetzt dran, und wer nach 15 Minuten?
- `rules.py`: Prometheus-Regeln aus SLOs: mehrere Fenster, mehrere Verbrauchsraten (Google SRE Workbook, Kapitel 5).
- `slo.py`: SLO-Dateien im Sloth-Format (prometheus/v1) lesen und prüfen.

Die [Specs](specs/) beschreiben das Zielbild und sind weiter gefasst als der Code. Regeln für Änderungen stehen im
[Engineering-Leitfaden](docs/engineering-guide.md).
