"""Wie viel Fehlerbudget ist übrig? Antwort für Slipway und für Menschen."""

import json
import urllib.parse
import urllib.request
from collections.abc import Callable
from datetime import date

from sentinel import events
from sentinel.rules import PERIOD_DAYS
from sentinel.slo import Slo

WARN_BELOW = 0.25
Query = Callable[[str], float | None]


def prometheus(url: str) -> Query:
    if not url.startswith(("http://", "https://")):
        raise ValueError("--prometheus muss mit http:// oder https:// beginnen")

    def query(expression: str) -> float | None:
        address = f"{url.rstrip('/')}/api/v1/query?{urllib.parse.urlencode({'query': expression})}"
        with urllib.request.urlopen(address, timeout=30) as response:
            result = json.load(response)["data"]["result"]
        value = float(result[0]["value"][1]) if result else None
        return None if value is None or value != value else value  # NaN: keine Anfragen

    return query


def _status(remaining: float | None) -> str:
    if remaining is None:
        return "unknown"
    return "exhausted" if remaining <= 0 else "warn" if remaining < WARN_BELOW else "ok"


def measure(slos: list[Slo], query: Query) -> dict:
    """Ohne Messwerte ist der Status unknown, nie ok."""
    items = []
    for slo in slos:
        used = query(slo.error_ratio(f"{PERIOD_DAYS}d"))
        burn = {name: query(slo.error_ratio(name)) for name in ("1h", "6h")}
        remaining = None if used is None else round(1 - used / slo.budget, 4)
        items.append({"slo_id": slo.id, "objective": slo.objective, "remaining": remaining,
                      "status": _status(remaining),
                      **{f"burn_rate_{name}": None if value is None else round(value / slo.budget, 2)
                         for name, value in burn.items()}})
    order = ("exhausted", "unknown", "warn", "ok")
    status = min((item["status"] for item in items), key=order.index, default="unknown")
    return {"service": slos[0].service, "window": f"{PERIOD_DAYS}d", "status": status, "slos": items}


def exhausted(result: dict, today: date) -> list[dict]:
    """Ein Ereignis je Ziel und Kalendermonat."""
    return [events.build("slo.budget_exhausted", {
        "slo_id": item["slo_id"], "service": result["service"], "remaining": item["remaining"],
        "window": result["window"], "burn_rate_1h": item["burn_rate_1h"],
    }, key=f"{item['slo_id']}|{today:%Y-%m}") for item in result["slos"] if item["status"] == "exhausted"]
