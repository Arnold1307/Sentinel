---
name: sentinel-bereitschaft
description: "Bereitschaftsplan prüfen oder ändern – Rotation, Vertretung, Eskalation, Zeitumstellung in oncall.py oder einer Plan-Datei."
---

# Bereitschaft

- Plan wie in `examples/oncall/`. Nur erfundene Personen und Adressen in Beispielen und Tests.
- Eine Rotation hat mindestens zwei Personen, ihr Start liegt auf dem Wechseltag. Die Eskalation beginnt bei 0 Minuten.
- Vertretungen haben Beginn und Ende und dürfen niemanden einsetzen, der selbst abwesend ist.
- Rechne in der Zeitzone des Plans; ein Wechsel bleibt bei der Zeitumstellung zur gleichen Ortszeit.

Prüfen: `sentinel oncall <plan> --check` und mit `--at` je einen Zeitpunkt vor und nach jedem Wechsel. Fertig, wenn alle Eskalationsstufen verschiedene Personen erreichen und keine Lücke bleibt.
