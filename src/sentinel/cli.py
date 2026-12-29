"""Betriebsziele als Code. Exit-Codes: 0 in Ordnung, 1 Befund, 2 Fehler."""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

from sentinel import budget, events, oncall, rules, slo


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sentinel", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    lint = commands.add_parser("lint", help="SLO-Dateien und Runbook-Verweise prüfen")
    lint.add_argument("files", nargs="+", type=Path)
    lint.add_argument("--root", default=".", type=Path, help="Bezug für relative Runbook-Pfade")

    generate = commands.add_parser("rules", help="Prometheus-Regeln erzeugen")
    generate.add_argument("files", nargs="+", type=Path)
    generate.add_argument("--root", default=".", type=Path)
    generate.add_argument("--out", type=Path, default=Path("out/rules"))

    rest = commands.add_parser("budget", help="verbleibendes Fehlerbudget eines Dienstes")
    rest.add_argument("file", type=Path)
    rest.add_argument("--root", default=".", type=Path)
    rest.add_argument("--prometheus", required=True, help="z. B. http://localhost:9090")
    rest.add_argument("--json", type=Path, dest="output", help="Beleg für slipway check --budget")
    rest.add_argument("--events", type=Path)

    duty = commands.add_parser("oncall", help="Wer hat Bereitschaft?")
    duty.add_argument("file", type=Path)
    duty.add_argument("--at", help="Zeitpunkt mit Zeitzone, z. B. 2026-12-24T03:00:00+01:00")
    duty.add_argument("--check", action="store_true", help="Plan auf Lücken prüfen")
    return parser


def _load(files: list[Path], root: Path) -> tuple[list[tuple[Path, list[slo.Slo]]], int]:
    loaded, count = [], 0
    for path in files:
        slos, problems = slo.load(path, root)
        loaded.append((path, slos))
        count += len(problems)
        for text in problems:
            print(text)
    return loaded, count


def _oncall(args) -> int:
    plan = oncall.load(args.file)
    moment = datetime.fromisoformat(args.at) if args.at else datetime.now(timezone.utc)
    if moment.tzinfo is None:
        raise ValueError("--at braucht eine Zeitzone")
    if args.check:
        found = oncall.problems(plan, moment.astimezone(plan.zone).date())
        for text in found:
            print(text)
        print(f"{plan.team}: {len(found)} Befunde")
        return 1 if found else 0
    print(f"{plan.team}, {moment.astimezone(plan.zone):%d.%m.%Y %H:%M}")
    for minutes, person in plan.chain(moment):
        print(f"  {'sofort' if minutes == 0 else f'nach {minutes} min':12}{person}")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "oncall":
            return _oncall(args)
        files = [args.file] if args.command == "budget" else args.files
        loaded, count = _load(files, args.root)
        if count:
            print(f"{count} Befunde")
            return 1
        if args.command == "lint":
            print(f"{sum(len(slos) for _, slos in loaded)} Ziele in Ordnung")
            return 0
        if args.command == "rules":
            args.out.mkdir(parents=True, exist_ok=True)
            for path, slos in loaded:
                target = args.out / f"{path.stem}.rules.yml"
                text = yaml.safe_dump(rules.generate(slos), sort_keys=False, allow_unicode=True, width=1000)
                target.write_text(f"# Erzeugt aus {path.name} mit sentinel rules. Nicht von Hand ändern.\n{text}",
                                  encoding="utf-8", newline="\n")
                print(target)
            return 0
        result = budget.measure(loaded[0][1], budget.prometheus(args.prometheus))
        for item in result["slos"]:
            left = "keine Messwerte" if item["remaining"] is None else f"{item['remaining']:.0%} übrig"
            print(f"{item['slo_id']:32}{item['status']:12}{left}")
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
        events.append(args.events, *budget.exhausted(result, datetime.now(timezone.utc).date()))
        return 0 if result["status"] in ("ok", "warn") else 1
    except (OSError, ValueError) as error:
        print(f"Fehler: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
