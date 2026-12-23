"""Vorführung: SLO prüfen, Regeln erzeugen, Bereitschaft auflösen."""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.chdir(ROOT)

from sentinel.cli import main  # noqa: E402


def run(expected: int, *args: str) -> None:
    print("\n$ sentinel", *args, flush=True)
    code = main(list(args))
    if code != expected:
        sys.exit(f"Erwartet war Exit-Code {expected}, erhalten {code}")


run(0, "lint", "examples/slo/shop-backend.yaml")
run(0, "rules", "examples/slo/shop-backend.yaml", "--out", "out/demo/rules")
run(0, "oncall", "examples/oncall/team-shop.yaml", "--at", "2026-12-22T03:00:00+01:00")
run(1, "oncall", "examples/oncall/team-shop.yaml", "--at", "2026-12-22T03:00:00+01:00", "--check")
print("\nDemo in Ordnung")
