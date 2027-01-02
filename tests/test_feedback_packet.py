from __future__ import annotations

import json

import pytest
from samples import (
    GITHUB_TOKEN,
    INTAKE,
    LINUX_PATH,
    PRIVATE_KEY,
    ROOT_PATH,
    UNC_PATH,
    WINDOWS_PATH,
    changed,
    schema,
    write_json,
)

from scripts import fde_feedback_packet as feedback
from scripts.fde_feedback_packet import (
    draft_feedback_from_target_receipt,
    feedback_packet_sha256,
    validate_feedback_packet,
)

NOW = "2026-08-07T12:00:00+00:00"
PACKET = {
    "schema_version": "fde.feedback.v1",
    "feedback_id": "feedback-latency-001",
    "source_run_id": "run-baseline-001",
    "producer": "example-runtime",
    "consumer": "fde",
    "observed_at": "2026-07-28T18:00:00+09:00",
    "plan": {
        "hypothesis": "long task reconstruction dominates open latency",
        "expected_effect": "reduce time to interactive",
        "verification_plan": ["compare short and long tasks"],
    },
    "do": {"actions": ["collect read-only timing"], "changed_artifacts": []},
    "check": {
        "outcome": "partial",
        "evidence": [{"kind": "trace", "ref": "run-baseline-001"}],
        "human_review": "pending",
    },
    "act": {
        "decision": "revise",
        "failure_kind": "insufficient_evidence",
        "update_targets": ["skill", "test"],
        "regression_test": "tests/test_feedback_packet.py",
        "rollback_path": "remove the candidate detector",
        "next_plan_input": "capture renderer phase timing",
    },
    "boundaries": {"external_actions_performed": False, "human_gate_required": True},
    "provenance": {"source_refs": [{"kind": "source", "ref": "metadata-summary"}]},
}
CHECK = {
    "name": "ok",
    "check_digest": "b" * 64,
    "status": "passed",
    "exit_code": 0,
    "duration_ms": 12,
    "output_digest": "c" * 64,
}
RECEIPT = {
    "schema": "fde.target_workflow_receipt.v1",
    "workflow_id": "unit",
    "manifest_digest": "a" * 64,
    "state": "human_review_required",
    "approval_gate": "review_packet",
    "checks": [CHECK],
    "expected_check_count": 1,
    "implementation_residue": "none",
    "operation_residue": "human_review_required",
    "external_public_residue": "approval_gated",
    "external_actions_performed": False,
}
ADOPT = {"act/decision": "adopt"}


@pytest.mark.parametrize(
    "changes",
    [
        {},
        {"plan/hypothesis": "emoji is valid: \U0001f680"},
        {
            "check/outcome": "met",
            "act/failure_kind": "none",
            "act/update_targets": ["none"],
            "act/decision": "hold",
        },
    ],
)
def test_valid_packets(changes) -> None:
    assert validate_feedback_packet(changed(PACKET, changes)) == []


@pytest.mark.parametrize(
    ("changes", "expected"),
    [
        ({"check/evidence": []}, "evidence"),
        ({"check/evidence": ["raw conversation text is not a pointer"]}, "evidence"),
        ({"do/actions": ["step"] * 17}, "do/actions"),
        ({"consumer": "another-controller"}, "consumer"),
        ({"feedback_id": "\ud800"}, "Unicode surrogate"),
        ({"plan/hypothesis": float("nan")}, "<root>: invalid JSON value"),
        ({"observed_at": "2026-07-28T18:00:00"}, "date-time"),
        ({"observed_at": "2026-W31-2T18:00:00+09:00"}, "date-time"),
        ({"feedback_id": " "}, "feedback_id"),
        ({"plan/hypothesis": "   "}, "hypothesis"),
        ({"act/next_plan_input": "\t"}, "next_plan_input"),
        ({"act/update_targets": ["none"]}, "none is only valid"),
        ({"act/failure_kind": "none"}, 'failure_kind none requires ["none"]'),
        (ADOPT, "adopt requires approved human review"),
        (
            {**ADOPT, "check/human_review": "rejected", "boundaries/human_gate_required": False},
            "conflicts with rejected",
        ),
        *(
            ({"act/next_plan_input": f"inspect {path}"}, "personal path")
            for path in (WINDOWS_PATH, WINDOWS_PATH.lower(), LINUX_PATH, ROOT_PATH, f"{ROOT_PATH}/auth.json", UNC_PATH)
        ),
        ({"do/changed_artifacts": [LINUX_PATH]}, "personal path"),
        *(
            ({"act/next_plan_input": secret}, "secret-like")
            for secret in (
                GITHUB_TOKEN,
                "github_pat_" + "x" * 40,
                "Bearer abcd+efghijklmnopqrstuvwxyz",
                "bearer " + "x" * 32,
                "xoxb-" + "A" * 48,
                "AKIA" + "A" * 16,
                "npm_" + "A" * 32,
                PRIVATE_KEY,
                "-----BEGIN PGP " + "PRIVATE KEY BLOCK-----",
            )
        ),
    ],
)
def test_invalid_packets(changes, expected) -> None:
    assert any(expected in error for error in validate_feedback_packet(changed(PACKET, changes)))


def test_errors_do_not_echo_the_rejected_secret() -> None:
    errors = validate_feedback_packet(changed(PACKET, {"check/evidence/0/ref": "Bearer " + "x" * 32}))
    assert errors
    assert "x" * 32 not in json.dumps(errors)


def test_adopt_needs_approval_of_the_exact_content() -> None:
    packet = changed(
        PACKET, {**ADOPT, "check/human_review": "approved", "boundaries/human_gate_required": False}
    )
    approved = {feedback_packet_sha256(packet)}
    assert any("FDE approval context" in error for error in validate_feedback_packet(packet))
    assert validate_feedback_packet(packet, approved_packet_sha256=approved) == []

    swapped = changed(packet, {"act/next_plan_input": "different action after approval"})
    errors = validate_feedback_packet(swapped, approved_packet_sha256=approved)
    assert any("FDE approval context" in error for error in errors)


@pytest.mark.parametrize(
    ("text", "error"),
    [
        ("{not-json", "JSONDecodeError"),
        ('{"feedback_id": NaN}', "ValueError"),
        ('{"act":{"decision":"adopt","decision":"revise"}}', "ValueError"),
        (" " * (128 * 1024 + 1), "ValueError"),
        ('{"x":' + "[" * 10000 + "0" + "]" * 10000 + "}", "RecursionError"),
    ],
)
def test_cli_rejects_unreadable_input_without_echo(tmp_path, cli, text, error) -> None:
    source = tmp_path / "invalid-feedback.json"
    source.write_text(text, encoding="utf-8")
    code, output = cli(feedback, "--input", source, "--json")
    result = json.loads(output)
    assert code == 1
    assert result["overall"] == "error"
    assert result["errors"] == [f"{error}: invalid feedback input"]
    assert source.name not in output
    assert "NaN" not in output


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("feedback_id", GITHUB_TOKEN),
        ("feedback_id", LINUX_PATH),
        ("feedback_id", "x" * 129),
        ("schema_version", GITHUB_TOKEN),
        ("schema_version", ["fde.feedback.v1"]),
    ],
)
def test_cli_shows_only_valid_identifiers(tmp_path, cli, field, value) -> None:
    source = write_json(tmp_path / "feedback.json", changed(PACKET, {field: value}))
    code, output = cli(feedback, "--input", source, "--json")
    assert code == 1
    assert json.loads(output)[field] is None


def test_schema_fixes_the_contract() -> None:
    contract = schema("fde_feedback_packet.v1")
    act = contract["properties"]["act"]
    assert contract["$id"].endswith("/fde_feedback_packet.v1.schema.json")
    assert contract["properties"]["schema_version"]["const"] == "fde.feedback.v1"
    assert contract["additionalProperties"] is False
    assert {"failure_kind", "regression_test"} <= set(act["required"])
    assert act["properties"]["update_targets"]["items"]["enum"] == [*feedback.UPDATE_TARGETS, "none"]


@pytest.mark.parametrize(
    ("changes", "decision", "outcome", "failure_kind"),
    [
        ({}, "hold", "met", "none"),
        ({"state": "blocked", "checks": [CHECK, {**CHECK, "status": "failed"}]}, "revise", "not_met", "check_failed"),
        ({"state": "trust_review_required"}, "revise", "not_met", "trust_or_lock"),
        ({"state": "locked"}, "revise", "not_met", "trust_or_lock"),
    ],
)
def test_draft_never_adopts(changes, decision, outcome, failure_kind) -> None:
    packet = draft_feedback_from_target_receipt(changed(RECEIPT, changes), intake=INTAKE, observed_at=NOW)
    act = packet["act"]
    assert validate_feedback_packet(packet) == []
    assert (act["decision"], packet["check"]["outcome"], act["failure_kind"]) == (decision, outcome, failure_kind)
    assert (act["update_targets"] == ["none"]) is (failure_kind == "none")
    assert packet["check"]["human_review"] == "pending"
    assert packet["boundaries"] == {"external_actions_performed": False, "human_gate_required": True}
    assert "adopt" not in json.dumps(packet)
    assert any("adopt" in error for error in validate_feedback_packet(changed(packet, ADOPT)))


def test_draft_rejects_another_return_schema() -> None:
    intake = changed(INTAKE, {"return_path/schema": "fde.feedback.v0"})
    with pytest.raises(ValueError, match="fde.feedback.v1"):
        draft_feedback_from_target_receipt(RECEIPT, intake=intake)


@pytest.fixture
def work(tmp_path, monkeypatch):
    """`--write` は今いる場所の下だけに書けるので、そこを試験用のフォルダにする。"""
    folder = tmp_path / "cwd"
    folder.mkdir()
    monkeypatch.chdir(folder)
    return folder


def test_cli_writes_a_draft_from_a_receipt(work, cli) -> None:
    receipt = write_json(work / "receipt.json", RECEIPT)
    manifest = write_json(work / "manifest.json", {"schema": "fde.target_workflow.v1", "intake": INTAKE})
    draft = work / "draft.json"
    code, output = cli(
        feedback, "--from-receipt", receipt, "--manifest", manifest, "--write", draft, "--json"
    )
    result = json.loads(output)
    written = json.loads(draft.read_text(encoding="utf-8"))
    assert code == 0
    assert (result["overall"], result["mode"], result["act_decision"]) == ("ok", "draft", "hold")
    assert (written["schema_version"], written["act"]["decision"]) == ("fde.feedback.v1", "hold")
    assert {item.name for item in work.iterdir()} == {"receipt.json", "manifest.json", "draft.json"}


def test_cli_does_not_write_outside_the_working_directory(work, cli) -> None:
    outside = work.parent / "outside.json"
    receipt = write_json(work / "receipt.json", RECEIPT)
    code, output = cli(feedback, "--from-receipt", receipt, "--write", outside, "--json")
    assert code == 1
    assert json.loads(output)["overall"] == "error"
    assert not outside.exists()


def test_cli_needs_exactly_one_source(tmp_path, cli) -> None:
    source = write_json(tmp_path / "feedback.json", PACKET)
    for args in ([], ["--input", source, "--from-receipt", source]):
        code, output = cli(feedback, *args, "--json")
        assert code == 1
        assert json.loads(output)["overall"] == "error"
