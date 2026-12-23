"""SLO-Dateien im Sloth-Format (prometheus/v1) lesen und prüfen."""

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

WINDOW = re.compile(r"\{\{\s*\.window\s*\}\}")
NAME = re.compile(r"[a-z][a-z0-9-]*")


@dataclass(frozen=True)
class Slo:
    service: str
    name: str
    objective: float
    error_query: str
    total_query: str
    alert: str
    labels: dict = field(default_factory=dict)
    annotations: dict = field(default_factory=dict)
    page_labels: dict = field(default_factory=dict)
    ticket_labels: dict = field(default_factory=dict)

    @property
    def id(self) -> str:
        return f"{self.service}/{self.name}"

    @property
    def budget(self) -> float:
        return round(1 - self.objective / 100, 10)

    def error_ratio(self, window: str) -> str:
        error, total = (WINDOW.sub(window, query).strip() for query in (self.error_query, self.total_query))
        return f"({error}) / ({total})"


def _problems(slo: Slo, path: Path, root: Path) -> list[str]:
    found = []
    if not NAME.fullmatch(slo.service) or not NAME.fullmatch(slo.name):
        found.append("service und name nur mit Kleinbuchstaben, Ziffern und Bindestrich")
    if not 0 < slo.objective < 100:
        found.append(f"objective {slo.objective} muss zwischen 0 und 100 liegen, 100 % lässt kein Budget")
    for label, query in (("error_query", slo.error_query), ("total_query", slo.total_query)):
        if not WINDOW.search(query):
            found.append(f"{label} braucht den Platzhalter {{{{.window}}}}")
    runbook = slo.annotations.get("runbook_url", "")
    if not runbook:
        found.append("runbook_url fehlt, nachts hilft kein Alarm ohne Anleitung")
    elif not runbook.startswith(("http://", "https://")) and not (root / runbook).is_file():
        found.append(f"Runbook {runbook} gibt es nicht")
    return [f"{path.name} {slo.id}: {text}" for text in found]


def load(path: Path, root: Path = Path(".")) -> tuple[list[Slo], list[str]]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("version") != "prometheus/v1":
        raise ValueError(f"{path}: version muss prometheus/v1 sein (Sloth-Format)")
    slos = []
    try:
        for item in data["slos"]:
            alerting, events = item.get("alerting") or {}, item["sli"]["events"]
            slos.append(Slo(
                data["service"], item["name"], float(item["objective"]), events["error_query"],
                events["total_query"], alerting.get("name") or f"{data['service']}-{item['name']}",
                {**(data.get("labels") or {}), **(alerting.get("labels") or {})}, alerting.get("annotations") or {},
                (alerting.get("page_alert") or {}).get("labels") or {"severity": "page"},
                (alerting.get("ticket_alert") or {}).get("labels") or {"severity": "ticket"}))
    except (KeyError, TypeError) as error:
        raise ValueError(f"{path}: Angabe fehlt oder ist falsch: {error}") from error
    problems = [text for slo in slos for text in _problems(slo, path, root)]
    if len({slo.name for slo in slos}) != len(slos):
        problems.append(f"{path.name}: Namen der Ziele müssen eindeutig sein")
    return slos, problems
