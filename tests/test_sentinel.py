import json
import threading
from datetime import date, datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
import yaml

from sentinel import budget, oncall, rules, slo
from sentinel.cli import main

ROOT = Path(__file__).resolve().parents[1]
SLO = ROOT / "examples/slo/shop-backend.yaml"
PLAN = ROOT / "examples/oncall/team-shop.yaml"
BERLIN = ZoneInfo("Europe/Berlin")


def changed(tmp_path, source, old, new):
    text = source.read_text(encoding="utf-8")
    assert old in text
    path = tmp_path / source.name
    path.write_text(text.replace(old, new), encoding="utf-8")
    return path


def test_example_is_clean():
    slos, problems = slo.load(SLO, ROOT)
    assert problems == [] and [s.id for s in slos] == ["shop-backend/availability"]
    assert slos[0].budget == 0.005


@pytest.mark.parametrize("old, new, message", [
    ("examples/runbooks/shop-backend.md", "fehlt.md", "gibt es nicht"),
    ('annotations: { runbook_url: "examples/runbooks/shop-backend.md" }', "annotations: {}", "runbook_url fehlt"),
    ("objective: 99.5", "objective: 100", "kein Budget"),
    ('status=~"5.."}[{{.window}}]', 'status=~"5.."}[5m]', "error_query braucht")])
def test_ak7_lint_findings(tmp_path, old, new, message):
    _, problems = slo.load(changed(tmp_path, SLO, old, new), ROOT)
    assert len(problems) == 1 and message in problems[0]


def test_ak1_two_page_steps_and_ticket_steps_per_objective():
    groups = rules.generate(slo.load(SLO, ROOT)[0])["groups"]
    page, ticket = groups[1]["rules"]
    assert page["labels"]["severity"] == "page" and ticket["labels"]["severity"] == "ticket"
    assert "ratio_rate1h" in page["expr"] and "ratio_rate6h" in page["expr"]
    assert "ratio_rate1d" in ticket["expr"] and "ratio_rate3d" in ticket["expr"]
    assert page["annotations"]["runbook_url"]
    recorded = {rule["record"].removeprefix("slo:sli_error:ratio_rate") for rule in groups[0]["rules"]}
    assert recorded == {"5m", "30m", "1h", "2h", "6h", "1d", "3d", "28d"}


def test_factors_follow_the_period():
    # 2 % von 28 Tagen in einer Stunde: 0,02 * 672 = 13,44 (im Workbook mit 30 Tagen: 14,4)
    assert [step.factor for step in rules.STEPS] == [13.44, 5.6, 2.8, 0.9333]


@pytest.mark.parametrize("ratio, status, remaining", [
    (0.0, "ok", 1.0), (0.004, "warn", 0.2), (0.005, "exhausted", 0.0), (0.01, "exhausted", -1.0),
    (None, "unknown", None)])
def test_budget_status(ratio, status, remaining):
    result = budget.measure(slo.load(SLO, ROOT)[0], lambda _: ratio)
    assert (result["status"], result["slos"][0]["remaining"]) == (status, remaining)


def test_ak4_exhausted_budget_is_one_event_per_window():
    result = budget.measure(slo.load(SLO, ROOT)[0], lambda _: 0.01)
    [first] = budget.exhausted(result, date(2026, 12, 1))
    [again] = budget.exhausted(result, date(2026, 12, 30))
    assert first["event_id"] == again["event_id"]
    assert first["payload"]["burn_rate_1h"] == 2.0


def test_budget_command_reads_prometheus(tmp_path):
    answers = {"value": "0.001"}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            body = json.dumps({"data": {"result": [{"value": [0, answers["value"]]}]}}).encode()
            self.send_response(200)
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    out = tmp_path / "budget.json"
    call = ["budget", str(SLO), "--root", str(ROOT), "--json", str(out),
            "--prometheus", f"http://127.0.0.1:{server.server_port}"]
    assert main(call) == 0
    assert json.loads(out.read_text(encoding="utf-8"))["status"] == "ok"
    answers["value"] = "NaN"
    assert main(call) == 1
    server.shutdown()
    server.server_close()


@pytest.mark.parametrize("moment, person", [
    ("2026-12-07T09:00", "anna"), ("2026-12-14T08:59", "anna"), ("2026-12-14T09:00", "ben"),
    ("2026-12-22T03:00", "anna"),  # Cem ist abwesend, Anna vertritt
    ("2026-12-28T09:00", "anna"), ("2027-03-29T08:59", "anna"), ("2027-03-29T09:00", "ben")])
def test_rotation_with_absence_and_clock_change(moment, person):
    at = datetime.fromisoformat(moment).replace(tzinfo=BERLIN)
    assert oncall.load(PLAN).member(at) == f"{person}@example.org"


def test_ak3_escalation_reaches_three_different_people():
    chain = oncall.load(PLAN).chain(datetime(2026, 12, 22, 3, tzinfo=BERLIN))
    assert [minutes for minutes, _ in chain] == [0, 15, 30]
    assert len({person for _, person in chain}) == 3


def test_plan_check_finds_double_weeks_and_absent_substitutes(tmp_path):
    found = oncall.problems(oncall.load(PLAN), date(2026, 12, 21))
    assert found == ["anna@example.org hat zwei Wochen hintereinander Bereitschaft ab 2026-12-21"]
    path = changed(tmp_path, PLAN, "overrides:\n", "overrides:\n  - { member: anna@example.org, from: 2026-12-24, "
                                                   "to: 2026-12-26, replaced_by: ben@example.org }\n")
    assert any("selbst abwesend" in text for text in oncall.problems(oncall.load(path), date(2026, 12, 21)))


@pytest.mark.parametrize("old, new", [("2026-12-07", "2026-12-08"), ("Europe/Berlin", "Mond/Krater"),
                                      ("team_lead: lea@example.org", "")])
def test_broken_plans_are_errors(tmp_path, old, new):
    assert main(["oncall", str(changed(tmp_path, PLAN, old, new))]) == 2


def test_rules_command_writes_yaml(tmp_path):
    assert main(["rules", str(SLO), "--root", str(ROOT), "--out", str(tmp_path)]) == 0
    data = yaml.safe_load((tmp_path / "shop-backend.rules.yml").read_text(encoding="utf-8"))
    assert len(data["groups"]) == 2
