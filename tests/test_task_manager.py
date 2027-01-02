from __future__ import annotations

import json
from datetime import datetime, timezone

import pytest
from samples import DELETE, changed, write_json

from scripts import fde_task_manager as manager
from scripts.fde_task_manager import InvalidTaskError, build_manager_plan, normalize_task

NOW = datetime(2026, 7, 27, 12, 0, tzinfo=timezone.utc)
TASK = {
    "schema": "fde.manager_task.v1",
    "task_id": "safe",
    "title": "安全な案件",
    "created_at": "2026-07-26T00:00:00Z",
    "people_impact": "none",
    "commitment": "none",
    "deadline": None,
    "harm_risk": "none",
    "external_boundary": "none",
    "runnable": True,
    "blocked_reason": None,
    "workflow_manifest": "examples/target_workflow.json",
    "target_repo": "../demo",
    "closure_rule": "evidence_required",
}


def task(task_id: str, **changes) -> dict:
    return {**TASK, "task_id": task_id, **changes}


def test_trust_and_commitment_outrank_internal_improvement() -> None:
    promise = task(
        "promise",
        people_impact="waiting_person",
        commitment="explicit",
        deadline="2026-07-27T10:00:00Z",
        harm_risk="reputation",
    )
    plan = build_manager_plan([task("internal"), promise], now=NOW)
    assert [item["task_id"] for item in plan["selected"]] == ["promise", "internal"]
    assert plan["selected"][0]["priority_reasons"][:3] == ["overdue", "explicit_commitment", "waiting_person"]


@pytest.mark.parametrize(
    ("changes", "route", "state"),
    [
        ({}, "target_workflow", "ready"),
        ({"external_boundary": "git_push"}, "human_review_required", "waiting_human_review"),
        ({"external_boundary": "unknown"}, "human_review_required", "unknown_external_boundary"),
        ({"runnable": False, "blocked_reason": "runtime_unavailable"}, "self_resolve", "blocked"),
        ({"workflow_manifest": None}, "inspect", "needs_workflow_mapping"),
    ],
)
def test_only_safe_registered_work_is_declared_ready(changes, route, state) -> None:
    plan = build_manager_plan([task("one", **changes)], now=NOW)
    item = plan["selected"][0]
    assert (item["route"], item["state"]) == (route, state)
    assert item["execute"] is (route == "target_workflow")
    assert item["closure_rule"] == "evidence_required"
    assert [entry["task_id"] for entry in plan["decision_box"]] == ["one"] * (route == "human_review_required")
    assert plan["external_actions_performed"] is False


def test_batch_is_limited_to_three_and_ties_go_to_the_oldest() -> None:
    days = {"new": 27, "oldest": 20, "middle": 25, "fourth": 26}
    tasks = [task(name, created_at=f"2026-07-{day}T09:00:00Z") for name, day in days.items()]
    plan = build_manager_plan(tasks, now=NOW, limit=3)
    assert [item["task_id"] for item in plan["selected"]] == ["oldest", "middle", "fourth"]
    assert [item["task_id"] for item in plan["queued"]] == ["new"]
    with pytest.raises(ValueError, match="between 1 and 3"):
        build_manager_plan(tasks, now=NOW, limit=4)


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"closure_rule": DELETE}, "closure_rule"),
        ({"people_impact": "maybe"}, "invalid task schema"),
        ({"commitment": "probably"}, "invalid task schema"),
        ({"harm_risk": "catastrophic"}, "invalid task schema"),
        ({"runnable": "yes"}, "invalid task schema"),
        ({"guessed_priority": 999}, "invalid task schema"),
    ],
)
def test_ambiguous_tasks_fail_closed(changes, message) -> None:
    with pytest.raises(InvalidTaskError, match=message):
        normalize_task(changed(TASK, changes), now=NOW)


def test_duplicate_task_ids_are_rejected() -> None:
    with pytest.raises(InvalidTaskError, match="duplicate task_id"):
        build_manager_plan([TASK, TASK], now=NOW)


def test_cli_rejects_oversized_input(tmp_path, cli) -> None:
    source = tmp_path / "too-large.json"
    source.write_bytes(b" " * (manager.MAX_INPUT_BYTES + 1))
    code, output = cli(manager, source, "--json")
    assert code == 1
    assert json.loads(output)["reason"] == "input exceeds 2 MiB"


def test_cli_prints_a_plan_and_keeps_utf8(tmp_path, cli) -> None:
    code, output = cli(manager, write_json(tmp_path / "tasks.json", {"tasks": [TASK]}), "--json")
    plan = json.loads(output)
    assert code == 0
    assert "安全な案件" in output
    assert plan["selected"][0]["task_id"] == "safe"
    assert "results" not in plan
    assert plan["external_actions_performed"] is False


@pytest.mark.parametrize("field", ["created_at", "deadline", "source_observed_at"])
@pytest.mark.parametrize(
    "value",
    ["", "not-a-date", "2026-13-40T00:00:00Z", "2026-08-10", "2026-08-10T12:00:00", "9999-12-31T12:00:00-23:59"],
)
def test_times_must_be_rfc3339_with_a_timezone(field, value) -> None:
    assert build_manager_plan([task("valid", **{field: "2026-08-10T12:00:00+09:00"})])["executable"]
    with pytest.raises(InvalidTaskError, match=f"invalid {field}"):
        build_manager_plan([task("broken", **{field: value})])
