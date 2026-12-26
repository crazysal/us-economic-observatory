"""Validate administrative skeleton only. No source fetching or empirical analysis."""
from pathlib import Path
import csv
import json
import sys

root = Path(__file__).resolve().parents[1]
required = [
    "AGENTS.md", "README.md", "PLAN.md",
    "docs/RESEARCH_PROTOCOL.md", "docs/DATA_CONTRACT.md", "docs/REVIEW_AND_RELEASE.md",
    "docs/OBSERVATORY_RUNBOOK.md", "config/runs/v2026.12.json", "config/series_template.csv", "releases/README.md",
    ".github/pull_request_template.md", ".github/ISSUE_TEMPLATE/work-package.md",
    "config/backlog.json", "data/sources_template.csv", "data/observations_template.csv",
    "research/claims_template.csv",
]
for f in required:
    assert (root / f).is_file(), f"missing required bootstrap file {f}"
data = json.loads((root / "config/backlog.json").read_text())
run = json.loads((root / data["run_config"]).read_text())
assert run["release_id"] == data["release"] and run["gate"] == "HOLD"
assert run["previous_release"] is None and run["comparison_modes"] == ["as_published", "restated"]
tasks = data["tasks"]
ids = [x["id"] for x in tasks]
assert len(set(ids)) == len(ids), "duplicate task ID"
assert data["gate"] == "HOLD", "administrative bootstrap unexpectedly authorizes research"
by_id = {x["id"]: x for x in tasks}
for task in tasks:
    assert task["status"] == "HOLD", f"task is not held: {task['id']}"
    assert task["scope"] and task["acceptance"], f"missing scope/criteria: {task['id']}"
    assert all(d in by_id for d in task["depends_on"]), f"unknown dependency: {task['id']}"
    assert task["id"] in (root / "PLAN.md").read_text(), f"task missing from plan: {task['id']}"
visiting, visited = set(), set()
def visit(task_id):
    assert task_id not in visiting, f"dependency cycle at {task_id}"
    if task_id in visited:
        return
    visiting.add(task_id)
    for dep in by_id[task_id]["depends_on"]:
        visit(dep)
    visiting.remove(task_id)
    visited.add(task_id)
for task_id in ids:
    visit(task_id)
for f in ("config/series_template.csv", "data/sources_template.csv", "data/observations_template.csv", "research/claims_template.csv"):
    with (root / f).open(newline="") as fp:
        rows = list(csv.reader(fp))
    assert len(rows) == 1 and len(set(rows[0])) == len(rows[0]), f"not header-only: {f}"
print(f"PASS: {len(tasks)} held work packages; dependency DAG acyclic; administrative files and header-only templates present.")
