#!/usr/bin/env python3
"""FDE task routing policy.

構造化済み案件を信用・約束・期限優先で並べ、1回に最大3件を
target workflow / self-resolve / human reviewへ振り分ける純粋な制御面。
executorや外部runtimeは持たず、このscript自体は外部操作を行わない。
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fde_common as common  # noqa: E402

TASK_SCHEMA = common.load_schema("fde_manager_task.v1")
SCHEMA = TASK_SCHEMA["properties"]["schema"]["const"]
MAX_INPUT_BYTES = 2 * 1024 * 1024
HOUR = 60 * 60
DEADLINE_WEIGHTS = (
    (24 * HOUR, 700, "deadline_within_24h"),
    (7 * 24 * HOUR, 300, "deadline_within_7d"),
)
WEIGHTS = {
    "commitment": {"explicit": (500, "explicit_commitment"), "implied": (200, "implied_commitment")},
    "people_impact": {
        "waiting_person": (400, "waiting_person"),
        "team_blocked": (350, "team_blocked"),
        "other": (100, "people_impact"),
    },
    "harm_risk": {
        "safety": (900, "safety_risk"),
        "financial": (600, "financial_risk"),
        "data": (500, "data_risk"),
        "reputation": (300, "reputation_risk"),
    },
}


class InvalidTaskError(ValueError):
    """Manager入力が安全に評価できない時のfail-closed例外。"""


def _parse_time(value: str, field: str) -> datetime:
    try:
        if common.is_rfc3339(value):
            return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)
    except (ValueError, OverflowError):
        pass
    raise InvalidTaskError(f"invalid {field}: RFC 3339 date-time with timezone is required")


def _priority(task: dict[str, Any], now: datetime) -> tuple[int, list[str]]:
    hits = []
    if task["deadline"] is not None:
        seconds_left = (_parse_time(task["deadline"], "deadline") - now).total_seconds()
        if seconds_left < 0:
            hits.append((1000, "overdue"))
        else:
            hits += [(w, reason) for limit, w, reason in DEADLINE_WEIGHTS if seconds_left <= limit][:1]
    hits += [table[task[field]] for field, table in WEIGHTS.items() if task[field] in table]
    return sum(weight for weight, _ in hits), [reason for _, reason in hits] or ["internal_queue"]


def _route(task: dict[str, Any]) -> tuple[str, bool, str]:
    if task["external_boundary"] == "unknown":
        return "human_review_required", False, "unknown_external_boundary"
    if task["external_boundary"] != "none":
        return "human_review_required", False, "waiting_human_review"
    if not task["runnable"] or task["blocked_reason"]:
        return "self_resolve", False, "blocked"
    if not task["workflow_manifest"]:
        return "inspect", False, "needs_workflow_mapping"
    return "target_workflow", True, "ready"


def normalize_task(payload: dict[str, Any], *, now: datetime | None = None) -> dict[str, Any]:
    missing = sorted(set(TASK_SCHEMA["required"]) - payload.keys())
    if missing:
        raise InvalidTaskError(f"missing fields: {', '.join(missing)}")
    if payload["schema"] != SCHEMA:
        raise InvalidTaskError("unsupported schema")
    if not common.is_valid(TASK_SCHEMA, payload):
        raise InvalidTaskError("invalid task schema")
    created_at = _parse_time(payload["created_at"], "created_at")
    if "source_observed_at" in payload:
        _parse_time(payload["source_observed_at"], "source_observed_at")
    score, reasons = _priority(payload, (now or datetime.now(timezone.utc)).astimezone(timezone.utc))
    route, execute, state = _route(payload)
    return {
        **payload,
        "created_at": created_at.isoformat(),
        "priority_score": score,
        "priority_reasons": reasons,
        "route": route,
        "execute": execute,
        "state": state,
    }


def build_manager_plan(
    tasks: list[dict[str, Any]], *, now: datetime | None = None, limit: int = 3
) -> dict[str, Any]:
    if not 1 <= limit <= 3:
        raise ValueError("limit must be between 1 and 3")
    current = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    ordered = sorted(
        (normalize_task(item, now=current) for item in tasks),
        key=lambda item: (-item["priority_score"], item["created_at"], item["task_id"]),
    )
    if len({item["task_id"] for item in ordered}) != len(ordered):
        raise InvalidTaskError("duplicate task_id")
    selected = ordered[:limit]
    return {
        "schema": "fde.manager_plan.v1",
        "generated_at": current.isoformat(),
        "goal": "他者への迷惑を止め、約束を守り、証拠ある完了を増やす",
        "selected": selected,
        "queued": ordered[limit:],
        "decision_box": [item for item in selected if item["route"] == "human_review_required"],
        "executable": [item for item in selected if item["execute"]],
        "external_actions_performed": False,
    }


def _load_tasks(path: Path) -> list[dict[str, Any]]:
    if path.stat().st_size > MAX_INPUT_BYTES:
        raise InvalidTaskError("input exceeds 2 MiB")
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("tasks")
    if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
        raise InvalidTaskError("input must be a task array or {tasks: [...]}")
    return data


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--limit", type=int, default=3)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        result = build_manager_plan(_load_tasks(args.input), limit=args.limit)
    except (OSError, ValueError, RecursionError) as exc:
        result = {
            "schema": "fde.manager_plan.v1",
            "state": "blocked",
            "failure_stage": "input_validation",
            "reason": str(exc),
            "external_actions_performed": False,
        }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result.get("state") == "blocked" else 0


if __name__ == "__main__":
    raise SystemExit(main())
