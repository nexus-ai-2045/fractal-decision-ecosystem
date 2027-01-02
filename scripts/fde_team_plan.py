#!/usr/bin/env python3
"""Validate FDE team_plan / no_team_reason packets (ADR-0004)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fde_common as common  # noqa: E402

MAX_BYTES = 64 * 1024
# 委任先に渡してはいけない責任。
FORBIDDEN_DELEGATE_RETURNS = (
    "final_decision",
    "publication_approval",
    "credential",
    "auth",
    "settings",
    "destructive",
    "merge",
    "push",
    "external_send",
)


def validate_team_plan(packet: dict[str, Any]) -> list[str]:
    errors = common.packet_errors("fde_team_plan.v1", packet, private_key=False)
    if packet.get("kind") != "team_plan" or not common.is_json_value(packet):
        return errors
    plan = packet.get("delegate_plan")
    for index, item in enumerate(plan if isinstance(plan, list) else []):
        returns = item.get("returns") if isinstance(item, dict) else None
        for value in returns if isinstance(returns, list) else []:
            if value in FORBIDDEN_DELEGATE_RETURNS:
                errors.append(f"delegate_plan/{index}/returns: forbidden responsibility {value}")
    if packet.get("stopline_owner") not in ("main_runtime", "human"):
        errors.append("stopline_owner: must remain main_runtime or human")
    return errors


def _result(errors: list[str], packet: dict[str, Any]) -> dict[str, Any]:
    shown = {} if errors else packet
    return {
        "overall": "error" if errors else "ok",
        "schema_version": shown.get("schema_version"),
        "kind": shown.get("kind"),
        "gate": "blocked" if errors else "ok",
        "external_actions_performed": False,
        "final_decision_retained_by_main": True,
        "errors": errors,
    }


def evaluate_team_plan(packet: dict[str, Any]) -> dict[str, Any]:
    return _result(validate_team_plan(packet), packet)


def _text(result: dict[str, Any]) -> str:
    lines = [f"FDE TEAM PLAN {result['overall'].upper()}"]
    lines += [f"kind: {result['kind']}", f"gate: {result['gate']}", "external_actions_performed: false"]
    return "\n- ".join(["\n".join(lines), *result["errors"]])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = evaluate_team_plan(common.load_object(args.input, MAX_BYTES))
    except (OSError, ValueError, RecursionError) as error:
        result = _result([f"{type(error).__name__}: invalid team plan input"], {})
    print(json.dumps(result, indent=2) if args.json else _text(result))
    return 0 if result["overall"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
