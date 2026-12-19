"""pytest plugin: dump per-test outcomes to $BOT_REPORT as JSON (a test fails if any phase/subtest fails)."""

import json
import os

_outcomes = {}
_collect_errors = 0
_rank = {"passed": 0, "skipped": 1, "failed": 2}


def pytest_runtest_logreport(report):
    if report.when != "call" and report.outcome == "passed":
        return
    outcome = report.outcome
    if hasattr(report, "wasxfail"):
        outcome = "skipped"
    prev = _outcomes.get(report.nodeid)
    if prev is None or _rank[outcome] > _rank[prev]:
        _outcomes[report.nodeid] = outcome


def pytest_collectreport(report):
    global _collect_errors
    if report.failed:
        _collect_errors += 1


def pytest_sessionfinish(session, exitstatus):
    path = os.environ.get("BOT_REPORT")
    if path:
        with open(path, "w") as f:
            json.dump({"outcomes": _outcomes, "collect_errors": _collect_errors}, f)
