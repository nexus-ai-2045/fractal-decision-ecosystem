"""activity evidence、contact packet、team plan の検査。"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
from samples import DELETE, GITHUB_TOKEN, ROOT, WINDOWS_PATH, changed, example, schema, write_json

from scripts import fde_activity_evidence as evidence
from scripts import fde_contact_packet as contact
from scripts import fde_team_plan as team
from scripts import no_transport_contact_check as contact_check

HEX_A, HEX_B = "a" * 64, "b" * 64
EVIDENCE = {
    "schema": "fde.activity-evidence.v1",
    "event_id": HEX_A,
    "content_hash": HEX_B,
    "actor_type": "human",
    "identity_status": "verified",
    "source": "manual",
    "occurred_at": "2026-08-10T12:00:00+09:00",
    "provenance": {"generated_by": None, "derived_from": [], "parent_event_id": None, "trace_id": None},
}
PROVENANCE = {
    "generated_by": "activity-log.v2",
    "derived_from": [HEX_B, "event:upstream-1"],
    "parent_event_id": HEX_B,
    "trace_id": "trace:01HXYZ",
}


@pytest.mark.parametrize("changes", [{}, {"provenance": PROVENANCE}])
def test_evidence_accepts_opaque_identifiers(changes) -> None:
    assert evidence.validate_activity_evidence(changed(EVIDENCE, changes)) == []


@pytest.mark.parametrize(
    ("place", "value"),
    [
        *((name, "must not cross the boundary") for name in ("content", "raw_text", "message", "prompt")),
        *((name, "must not cross the boundary") for name in ("response", "url", "destination")),
        ("event_id", "event-1"),
        ("content_hash", "A" * 64),
        ("actor_type", "person"),
        ("identity_status", "trusted"),
        ("occurred_at", "2026-08-10T12:00:00"),
        ("source", WINDOWS_PATH),
        ("source", GITHUB_TOKEN),
        ("source", "\ud800"),
        ("source", "https://example.invalid/event"),
        ("source", "free form body"),
        ("provenance/generated_by", "https://example.invalid/private"),
        ("provenance/trace_id", "https://example.invalid/private"),
        ("provenance/derived_from", ["free form body"]),
        ("provenance/derived_from", ["https://example.invalid/private"]),
    ],
)
def test_evidence_rejects_content_routing_and_bad_values(place, value) -> None:
    assert evidence.validate_activity_evidence(changed(EVIDENCE, {place: value}))


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        ('{"schema":"a","schema":"b"}', "duplicate_json_key"),
        ('{"value":NaN}', "non_finite_json_number"),
        (" " * (evidence.MAX_ACTIVITY_EVIDENCE_BYTES + 1), "input_too_large"),
        ('{"private-name":"a","private-name":"b"}', "duplicate_json_key"),
        ("{not-json", "invalid_json"),
    ],
)
def test_evidence_cli_reports_only_a_reason_code(tmp_path, cli, text, reason) -> None:
    source = tmp_path / "private-name.json"
    source.write_text(text, encoding="utf-8")
    code, output = cli(evidence, "--input", source, "--json")
    assert code == 1
    assert json.loads(output)["errors"] == [reason]
    assert "private-name" not in output


def test_evidence_cli_reports_a_read_only_receipt(tmp_path, cli) -> None:
    code, output = cli(evidence, "--input", write_json(tmp_path / "evidence.json", EVIDENCE), "--json")
    result = json.loads(output)
    assert code == 0
    assert result["overall"] == "contract_valid"
    assert result["external_actions_performed"] is False


def test_complete_contact_packet_is_reviewable_but_never_sent() -> None:
    result = contact.evaluate_contact_packet(example("contact_packet"))
    assert result["overall"] == "ok"
    assert result["gate"] == "review_ready"
    assert result["contact_action"] == "blocked"
    assert result["transport_adapter_approved"] is False
    assert result["external_actions_performed"] is False
    assert "transport_unapproved_contact_blocked" in result["blocked_reasons"]


@pytest.mark.parametrize(
    ("changes", "expected"),
    [
        ({"data_boundary/ttl": DELETE}, "missing:ttl"),
        ({"safety/transport_adapter_status": "approved"}, "transport_adapter_status"),
        ({"closure/next_contact_allowed": True}, "next_contact_allowed"),
        ({"purpose": f"inspect {WINDOWS_PATH}"}, "personal path"),
        ({"consent/consent_scope": f"token {GITHUB_TOKEN}"}, "secret-like"),
    ],
)
def test_contact_packet_rejections(changes, expected) -> None:
    result = contact.evaluate_contact_packet(changed(example("contact_packet"), changes))
    assert result["overall"] == "error"
    assert result["contact_action"] == "blocked"
    assert result["transport_adapter_approved"] is False
    assert any(expected in reason for reason in [*result["blocked_reasons"], *result["errors"]])


def test_contact_cli_accepts_the_example(tmp_path, cli) -> None:
    code, output = cli(contact, "--input", write_json(tmp_path / "contact.json", example("contact_packet")), "--json")
    result = json.loads(output)
    assert code == 0
    assert (result["gate"], result["contact_action"]) == ("review_ready", "blocked")
    assert result["external_actions_performed"] is False


@pytest.mark.parametrize("kind", ["team_plan", "no_team_reason"])
def test_team_examples_are_valid_and_keep_the_final_decision(kind) -> None:
    result = team.evaluate_team_plan(example(kind))
    assert (result["overall"], result["kind"]) == ("ok", kind)
    assert result["final_decision_retained_by_main"] is True
    assert result["external_actions_performed"] is False


@pytest.mark.parametrize(
    ("kind", "changes", "expected"),
    [
        ("team_plan", {"delegate_plan/0/returns": ["final_decision", "evidence"]}, "final_decision"),
        ("team_plan", {"stopline_owner": "delegate"}, "stopline_owner"),
        ("team_plan", {"task": f"inspect {WINDOWS_PATH}"}, "personal path"),
        ("no_team_reason", {"reason": DELETE}, "oneOf"),
    ],
)
def test_team_plan_rejections(kind, changes, expected) -> None:
    errors = team.validate_team_plan(changed(example(kind), changes))
    assert any(expected in error for error in errors)


def test_team_cli_accepts_the_example(tmp_path, cli) -> None:
    code, output = cli(team, "--input", write_json(tmp_path / "plan.json", example("team_plan")), "--json")
    result = json.loads(output)
    assert code == 0
    assert (result["overall"], result["kind"]) == ("ok", "team_plan")


def test_schemas_pin_versions_and_stops() -> None:
    evidence_schema, contact_schema = schema("fde_activity_evidence.v1"), schema("fde_contact_packet.v1")
    assert evidence_schema["properties"]["schema"]["const"] == "fde.activity-evidence.v1"
    assert evidence_schema["properties"]["event_id"]["pattern"] == "^[0-9a-f]{64}$"
    assert evidence_schema["additionalProperties"] is contact_schema["additionalProperties"] is False
    fields = contact_schema["properties"]
    assert fields["schema_version"]["const"] == "fde.contact_packet.v1"
    assert fields["safety"]["properties"]["transport_adapter_status"]["const"] == "unapproved"
    assert fields["closure"]["properties"]["next_contact_allowed"]["const"] is False
    plan, reason = (item["properties"] for item in schema("fde_team_plan.v1")["oneOf"])
    assert plan["schema_version"]["const"] == "fde.team_plan.v1"
    assert (plan["kind"]["const"], reason["kind"]["const"]) == ("team_plan", "no_team_reason")


CONTRACT_FILES = (contact_check.CONTRACT, contact_check.SCHEMA, contact_check.VALIDATOR)


@pytest.fixture
def contract_copy(tmp_path) -> Path:
    for name in CONTRACT_FILES:
        (tmp_path / name).parent.mkdir(exist_ok=True)
        shutil.copy(ROOT / name, tmp_path / name)
    assert contact_check.evaluate(tmp_path)["errors"] == []
    return tmp_path


@pytest.mark.parametrize(
    ("name", "old", "new", "expected"),
    [
        (contact_check.CONTRACT, "ttl:", "", "missing required term: ttl:"),
        (contact_check.SCHEMA, "fde.contact_packet.v1", "x", "contact schema_version const"),
        (contact_check.SCHEMA, '"unapproved"', '"approved"', "pin transport_adapter_status"),
        (contact_check.SCHEMA, '"const": false', '"const": 0', "pin closure.next_contact_allowed"),
        (contact_check.SCHEMA, "{", "", "contact schema unreadable"),
        (contact_check.VALIDATOR, "import json", "p2p" + "_connect = 1", "transport implementation term"),
    ],
)
def test_contact_contract_changes_are_reported(contract_copy, name, old, new, expected) -> None:
    target = contract_copy / name
    target.write_text(target.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
    assert any(expected in error for error in contact_check.evaluate(contract_copy)["errors"])


@pytest.mark.parametrize("name", ["a.py", "a.ps1", "a.html", "a.toml", ".py", ".html", "deep/.ps1", "deep/.toml"])
def test_transport_code_is_found_in_every_code_file(contract_copy, name) -> None:
    (contract_copy / name).parent.mkdir(exist_ok=True)
    (contract_copy / name).write_text("x = Bluetooth" + "Socket()", encoding="utf-8")
    assert contact_check.evaluate(contract_copy)["errors"] == [
        f"{name}: transport implementation term is not approved: Bluetooth" + "Socket"
    ]


@pytest.mark.parametrize("name", CONTRACT_FILES)
def test_missing_contact_contract_files_are_reported(contract_copy, name) -> None:
    (contract_copy / name).unlink()
    assert f"{name} is missing" in contact_check.evaluate(contract_copy)["errors"]
