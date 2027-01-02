#!/usr/bin/env python3
"""FDE closed-loop workflow manifest を strict / read-only で検証する。"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

WORKFLOW = Path(__file__).resolve().parents[1] / "fde_workflow.yaml"

LOOP = (
    "goal_and_boundary capability_inventory roadmap preflight implement verify "
    "operational_guarantee feedback system_update"
).split()

# fde_workflow.yaml が満たすべき値。順序も含めて一致しなければ止める。
CONTRACT: dict[str, Any] = {
    "schema_version": "fde.workflow.v4",
    "control_plane": "FDE",
    "workflow_profile": "repository_closeout",
    "external_actions_performed": False,
    "external_action_scope": "this_check_invocation_only",
    "external_authority_policy": "optional_workspace_enrichment",
    "autonomy_enforcement": "schema_bound",
    "states": (
        "intake goal_and_boundary capability_inventory scope roadmap orchestrate preflight implement "
        "verify operational_guarantee review_packet feedback system_update closeout external_approval_required"
    ).split(),
    "closed_loop_sequence": LOOP,
    "capability_inventory_order": (
        "official_capability oss_prior_art local_ssot existing_wrapper_or_library gap_only_to_implement"
    ).split(),
    "verification_layers": "lint unit integration smoke e2e regression".split(),
    "system_update_targets": "route skill gate test ssot roadmap".split(),
    "learning_adoption_requires": "evidence rollback_path adoption_gate".split(),
    "feedback_contract": (
        "failure_kind evidence system_update_target regression_test promotion_decision rollback_path"
    ).split(),
    "closed_loop_transitions": [f"{a}->{b}" for a, b in zip(LOOP, [*LOOP[1:], LOOP[0]])],
    "state_evidence_contract": [
        "goal_and_boundary=goal+boundary",
        "capability_inventory=inventory+gap_only_to_implement",
        "roadmap=owner+done_when",
        "preflight=environment+authority+stopline",
        "implement=diff",
        "verify=test_evidence",
        "operational_guarantee=receipt+residue",
        "feedback=failure_kind+postmortem_action",
        "system_update=updated_artifact+regression_test+rollback_path",
    ],
    "state_gate_bindings": [
        "preflight=fde_workflow_check",
        "verify=compileall+git_diff_check+pytest",
        "operational_guarantee=remote_ci+human_review_receipt",
        "system_update=fde_workflow_check+regression_test",
        "external_approval_required=human_review",
    ],
    "learning_return_to": "goal_and_boundary",
    "blocked_transitions": (
        "public_release repository_visibility_change external_send patent_filing credential_change "
        "auth_settings_change destructive_operation"
    ).split(),
    "required_local_gates": "target_workflow_runner no_transport_contact_check pytest".split(),
    "target_workflow_runner": {
        "manifest_schema": "fde.target_workflow.v1",
        "stop_at": "review_packet",
        "receipt": "metadata_only",
        "external_actions_performed": False,
    },
    "delivery_lanes": ["decision_experience", "autonomous_execution"],
    "autonomy_contract": [
        "intake=owner+scope+goal+external_boundary+return_path",
        "execution_stop=review_packet",
        "promotion=local_verification+operational_receipt+human_review",
        "return_packet=fde.feedback.v1",
        "future_handoff=owner+trigger_or_due+evidence_path+success_condition+failure_condition+next_action",
        "cleanup=merged+post_merge_verification+explicit_cleanup_approval",
    ],
}
NOT_REPORTED = {
    "schema_version",
    "external_actions_performed",
    "external_action_scope",
    "learning_adoption_requires",
    "blocked_transitions",
    "required_local_gates",
}

TOP_LEVEL = re.compile(r"([a-z][a-z0-9_]*):(?: (.*))?")
LIST_ITEM = re.compile(r"  - (\S.*)")
MAPPING_ITEM = re.compile(r"  ([a-z][a-z0-9_]*): (\S.*)")


def _scalar(raw: str) -> object:
    return {"true": True, "false": False}.get(raw, raw)


class _Parser:
    """使う形だけに絞った YAML を読み、あいまいな書き方はすべて誤りにする。"""

    def __init__(self) -> None:
        self.data: dict[str, Any] = {}
        self.active: str | None = None

    def top_level(self, key: str, raw: str | None) -> str | None:
        self.active = None
        if key not in CONTRACT:
            return f"unknown key: {key}"
        if key in self.data:
            return f"duplicate key: {key}"
        is_scalar = not isinstance(CONTRACT[key], (list, dict))
        if raw is None and is_scalar:
            return f"scalar key requires a value: {key}"
        if raw is not None and not is_scalar:
            return f"list key cannot have a scalar value: {key}"
        if is_scalar:
            self.data[key] = _scalar(raw or "")
        else:
            self.data[key] = type(CONTRACT[key])()
            self.active = key
        return None

    def line(self, line: str) -> str | None:
        """1 行を読み、誤りがあればその説明を返す。"""
        if "\t" in line or "#" in line:
            return "comments and tabs are not allowed"
        if match := TOP_LEVEL.fullmatch(line):
            return self.top_level(*match.groups())
        target = self.data.get(self.active or "")
        if isinstance(target, dict) and (match := MAPPING_ITEM.fullmatch(line)):
            key, raw = match.groups()
            if key not in CONTRACT[self.active]:
                return f"unknown mapping key in {self.active}: {key}"
            if key in target:
                return f"duplicate mapping key in {self.active}: {key}"
            target[key] = _scalar(raw)
            return None
        if isinstance(target, list) and (match := LIST_ITEM.fullmatch(line)):
            if match[1] in target:
                return f"duplicate list item in {self.active}: {match[1]}"
            target.append(match[1])
            return None
        return "invalid manifest syntax"


def _contract_error(key: str, expected: object, actual: object) -> str | None:
    if actual == expected:
        return None
    if isinstance(expected, list):
        return f"{key} is missing, contains unknown values, or is out of order"
    if isinstance(expected, dict):
        return f"{key} is missing, contains unknown values, or has invalid values"
    return f"invalid {key}: expected {expected!r}, got {actual!r}"


def evaluate(workflow: Path = WORKFLOW) -> dict[str, object]:
    parser = _Parser()
    errors = []
    if workflow.exists():
        for number, line in enumerate(workflow.read_text(encoding="utf-8").splitlines(), start=1):
            if line and (problem := parser.line(line)):
                errors.append(f"line {number}: {problem}")
        errors += [f"missing required key: {key}" for key in CONTRACT if key not in parser.data]
    else:
        errors.append("fde_workflow.yaml is missing")
    data = parser.data
    errors += filter(None, (_contract_error(key, CONTRACT[key], value) for key, value in data.items()))

    def reported(key: str) -> object:
        expected = CONTRACT[key]
        return data.get(key, type(expected)() if isinstance(expected, (list, dict)) else None)

    return {
        "overall": "error" if errors else "ok",
        "external_actions_performed": data.get("external_actions_performed"),
        "external_action_scope": data.get("external_action_scope"),
        "errors": errors,
        "workflow": {key: reported(key) for key in CONTRACT if key not in NOT_REPORTED},
    }


def main() -> int:
    result = evaluate()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["overall"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
