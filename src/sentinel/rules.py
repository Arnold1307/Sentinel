"""Prometheus-Regeln aus SLOs: mehrere Fenster, mehrere Verbrauchsraten (Google SRE Workbook, Kapitel 5).

Eine Stufe meldet, wenn der angegebene Teil des Budgets im langen Fenster verbraucht wurde und das kurze
Fenster zeigt, dass es noch anhält. Die Faktoren hängen vom SLO-Zeitraum ab und werden deshalb berechnet.
"""

from dataclasses import dataclass

from sentinel.slo import Slo

PERIOD_DAYS = 28
HOURS = {"5m": 1 / 12, "30m": 0.5, "1h": 1, "2h": 2, "6h": 6, "1d": 24, "3d": 72}


@dataclass(frozen=True)
class Step:
    severity: str
    consumed: float
    long: str
    short: str

    @property
    def factor(self) -> float:
        return round(self.consumed * PERIOD_DAYS * 24 / HOURS[self.long], 4)


STEPS = (Step("page", 0.02, "1h", "5m"), Step("page", 0.05, "6h", "30m"),
         Step("ticket", 0.10, "1d", "2h"), Step("ticket", 0.10, "3d", "6h"))


def _metric(window: str) -> str:
    return f"slo:sli_error:ratio_rate{window}"


def _alert(slo: Slo, severity: str) -> dict:
    match = f'slo_id="{slo.id}"'
    parts = [f"({_metric(s.long)}{{{match}}} > {s.factor:g} * {slo.budget:g} and "
             f"{_metric(s.short)}{{{match}}} > {s.factor:g} * {slo.budget:g})" for s in STEPS if s.severity == severity]
    text = "sofort handeln" if severity == "page" else "in den nächsten Tagen ansehen"
    return {
        "alert": slo.alert, "expr": " or ".join(parts),
        "labels": {**slo.labels, "service": slo.service, "slo_id": slo.id,
                   **(slo.page_labels if severity == "page" else slo.ticket_labels)},
        "annotations": {"summary": f"{slo.id}: Fehlerbudget sinkt zu schnell, {text}", **slo.annotations},
    }


def generate(slos: list[Slo]) -> dict:
    groups = []
    for slo in slos:
        labels = {"service": slo.service, "slo_id": slo.id}
        windows = [*HOURS, f"{PERIOD_DAYS}d"]
        groups.append({"name": f"slo-{slo.service}-{slo.name}-messung", "rules": [
            {"record": _metric(window), "expr": slo.error_ratio(window), "labels": labels} for window in windows]})
        groups.append({"name": f"slo-{slo.service}-{slo.name}-alarm",
                       "rules": [_alert(slo, "page"), _alert(slo, "ticket")]})
    return {"groups": groups}
