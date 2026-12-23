# Sentinel – Betrieb, SLOs und Bereitschaft

> **Ein aufgebrauchtes Fehlerbudget stoppt das nächste Release, nicht nur eine Kurve im Dashboard.**

Aus einer SLO-Datei im Sloth-Format erzeugt Sentinel Prometheus-Regeln mit mehreren Zeitfenstern. Jeder Alarm braucht ein Runbook, das es wirklich gibt. Die Bereitschaft steht als Datei im Repo und wird auf Lücken geprüft.

Status: **erste Version (0.1.0)**, Kommandozeile und GitHub Action, noch ohne Einsatz in einem fremden Team · Phase 10 der SDLC-Kette · MIT

## In zwei Minuten ausprobieren

Braucht Python 3.12 oder neuer. Kein Server, kein Konto.

```bash
git clone https://github.com/Arnold1307/Sentinel.git && cd Sentinel
pip install -e ".[test]"
python demo/run_demo.py     # erfundene Daten, Ergebnis in out/demo
```

Im eigenen Repo:

```bash
sentinel lint slo/shop.yaml
```

## Befehle

| Befehl | Zweck |
|---|---|
| `sentinel lint <slo…>` | SLO-Dateien und Runbook-Verweise prüfen |
| `sentinel rules <slo…>` | Aufzeichnungs- und Alarmregeln für Prometheus erzeugen |
| `sentinel budget <slo> --prometheus …` | verbleibendes Budget, Beleg für `slipway check --budget` |
| `sentinel oncall <plan> [--at …] [--check]` | Wer hat Bereitschaft, und wo sind Lücken? |

Exit-Codes: `0` in Ordnung, `1` Befund, `2` Fehler im Aufruf oder in einer Datei.

Sentinel schreibt Ereignisse nach `sdlc-event/v1` in eine Datei (`--events`). Prüfen und zustellen übernimmt `sdlc-events` aus [sdlc-contracts](https://github.com/Arnold1307/sdlc-contracts).

**Nachgewiesen:** Mit `promtool` geprüft: 10 Regeln gültig, Alarm bei 20 % Fehlern, Ruhe bei 0,1 %.

## In GitHub Actions

```yaml
permissions: { contents: read }
steps:
  - uses: actions/checkout@v7
  - uses: Arnold1307/Sentinel@main     # für den Betrieb auf einen Commit festlegen
    with:
      args: lint slo/shop.yaml
```

## Grenzen

- Sentinel verschickt keine Alarme. Das macht Alertmanager.
- Kein Dashboard und kein Alarm-Router, anders als in den Specs.

## Mehr

- [Einführung](INTRODUCTION.md) und [Demo im Detail](docs/local-demo.md)
- [Engineering-Leitfaden](docs/engineering-guide.md) und [Agent-Anweisungen](AGENTS.md)
- [Zielbild als Grafik](docs/overview.svg). Es zeigt mehr, als heute umgesetzt ist.
- Specs: [01](specs/01-vision-und-abgrenzung.md), [02](specs/02-anforderungen.md), [03](specs/03-schnittstellen-und-ereignisse.md), [04](specs/04-architektur-und-plan.md). Sie beschreiben das Ziel; bei Abweichungen gilt der Code und der Abschnitt „Grenzen“.
- Alle Werkzeuge zusammen: `python chain-demo/run.py` in [sdlc-plattform](https://github.com/Arnold1307/sdlc-plattform)
