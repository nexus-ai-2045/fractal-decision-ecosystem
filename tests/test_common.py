"""自前の小さな schema 検証器が、jsonschema と同じ判定をすることを確かめる。"""

from __future__ import annotations

import copy
import random
from collections.abc import Iterator
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from samples import DELETE, ROOT, changed, example, schema
from test_feedback_packet import PACKET, RECEIPT
from test_packets import EVIDENCE
from test_task_manager import TASK

from scripts import fde_common as common

NAMES = sorted(item.name.removesuffix(".schema.json") for item in (ROOT / "schemas").iterdir())
TRUST = {
    "registry_id": "demo",
    "base_commit": "0" * 40,
    "head": "0" * 40,
    "tree": "0" * 40,
    "script_hashes": {"ok": "0" * 64},
}
VALID = {
    "fde_activity_evidence.v1": [EVIDENCE],
    "fde_contact_packet.v1": [example("contact_packet")],
    "fde_feedback_packet.v1": [PACKET],
    "fde_manager_task.v1": [TASK],
    "fde_route_failure.v1": ["none"],
    "fde_target_workflow.v1": [example("target_workflow")],
    "fde_target_workflow_receipt.v1": [
        {**RECEIPT, "trust_attestation": TRUST, "evidence_integrity": "local_unsealed_consistency"}
    ],
    "fde_team_plan.v1": [example("team_plan"), example("no_team_reason")],
}
REPLACEMENTS = [
    *(DELETE, None, True, False, 0, 1, 1.0, -1, 600, 601, 1.5, "", " ", "none", "x" * 2000),
    *("a" * 64, [], {}, ["none"], [1, True], [1, 1.0], [{"a": 1}, {"a": 1}], ["a", "a"], {"extra": 1}),
]


def places(value: Any, prefix: str = "") -> Iterator[str]:
    items = value.items() if isinstance(value, dict) else enumerate(value) if isinstance(value, list) else ()
    for key, item in items:
        yield f"{prefix}{key}"
        yield from places(item, f"{prefix}{key}/")


def mutations(value: Any, count: int) -> Iterator[Any]:
    """1 か所から 3 か所を、型や長さの違う値に置き換える。"""
    yield value
    yield from (item for item in REPLACEMENTS if item is not DELETE)
    rng = random.Random(0)
    for _ in range(count):
        result = copy.deepcopy(value)
        for _ in range(rng.randint(1, 3)):
            if options := list(places(result)):
                result = changed(result, {rng.choice(options): rng.choice(REPLACEMENTS)})
        if isinstance(result, dict) and rng.random() < 0.1:
            result["unknown_field"] = 1
        yield result


def test_every_schema_has_a_valid_sample() -> None:
    assert sorted(VALID) == NAMES


@pytest.mark.parametrize("name", NAMES)
def test_violations_match_jsonschema(name) -> None:
    rules = schema(name)
    Draft202012Validator.check_schema(rules)
    reference = Draft202012Validator(rules)
    rejected = 0
    for valid in VALID[name]:
        assert common.schema_errors(rules, valid) == []
        for value in mutations(valid, 300):
            expected = sorted(
                f"{'/'.join(map(str, error.absolute_path)) or '<root>'}: invalid {error.validator}"
                for error in reference.iter_errors(value)
            )
            assert sorted(common.schema_errors(rules, value)) == expected, value
            rejected += bool(expected)
    assert rejected


def test_nan_does_not_pass_a_limit() -> None:
    """jsonschema は NaN を上限・下限の違反と見ない。時間の上限が効かなくなるので、ここでは拒否する。"""
    manifest = changed(example("target_workflow"), {"checks/0/timeout_seconds": float("nan")})
    assert not common.is_valid(schema("fde_target_workflow.v1"), manifest)


@pytest.mark.parametrize("name", NAMES)
def test_schemas_use_only_supported_keywords(name) -> None:
    """検証器の知らない語は黙って無視されるので、schema に足した時はここで止める。"""
    supported = set(
        "$schema $id title description x-definitions format type const enum anyOf oneOf pattern minLength "
        "maxLength minItems maxItems uniqueItems minimum exclusiveMinimum maximum required properties "
        "additionalProperties items".split()
    )

    def keywords(rules: Any) -> Iterator[str]:
        if not isinstance(rules, dict):
            return
        yield from rules
        nested = [*rules.get("properties", {}).values(), rules.get("items"), rules.get("additionalProperties")]
        for child in [*nested, *rules.get("anyOf", []), *rules.get("oneOf", [])]:
            yield from keywords(child)

    assert set(keywords(schema(name))) <= supported


@pytest.mark.parametrize(
    ("text", "valid"),
    [
        ("2026-07-28T18:00:00Z", True),
        ("2026-07-28t18:00:00.123z", True),
        ("2026-07-28T18:00:00+09:00", True),
        ("2026-07-28T18:00:00", False),
        ("2026-07-28 18:00:00Z", False),
        ("2026-02-30T18:00:00Z", False),
        ("2026-07-28T25:00:00Z", False),
    ],
)
def test_rfc3339(text, valid) -> None:
    assert common.is_rfc3339(text) is valid
