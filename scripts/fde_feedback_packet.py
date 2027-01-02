#!/usr/bin/env python3
"""FDE cross-runtime feedback packetをread-onlyで検証する。"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fde_common as common  # noqa: E402

SCHEMA_VERSION = "fde.feedback.v1"
MAX_FEEDBACK_PACKET_BYTES = 128 * 1024
UPDATE_TARGETS = ("route", "skill", "gate", "test", "ssot", "roadmap")
DIGEST = re.compile(r"[0-9a-fA-F]{16,128}")


def feedback_packet_sha256(packet: dict[str, Any]) -> str:
    canonical = json.dumps(packet, allow_nan=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _token(value: Any, fallback: str, limit: int = 128) -> str:
    """識別子に使える文字だけを残す。"""
    return re.sub(r"[^A-Za-z0-9._:-]+", "-", str(value).strip()).strip("-._:")[:limit] or fallback


def _prose(value: Any, fallback: str, limit: int) -> str:
    return " ".join(str(value or fallback).split())[:limit] or fallback


def _receipt_ref(ref: str) -> dict[str, str]:
    return {"kind": "receipt", "ref": _token(ref, ref, 256)}


def _check_evidence(check: dict[str, Any]) -> dict[str, str]:
    ref = f"receipt:check:{_token(check.get('name') or 'check', 'check')}"
    ref += f":{_token(check.get('status') or 'unknown', 'unknown')}"
    digest = str(check.get("check_digest") or check.get("output_digest") or "")
    return _receipt_ref(f"{ref}:{digest[:32]}" if DIGEST.fullmatch(digest) else ref)


def _next_step(state: str, checks: list[Any]) -> tuple[list[str], dict[str, Any]]:
    """受領書の状態から、行ったことと次の判断を決める。採用 (adopt) は決して出さない。"""
    statuses = [item.get("status") if isinstance(item, dict) else None for item in checks]
    if state == "human_review_required" and checks and all(item == "passed" for item in statuses):
        actions = ["run registered local checks", "stop at review_packet", "draft fde.feedback.v1 for human review"]
        plan = "human review of review_packet receipt; do not auto-apply learning"
        decision, kind, targets = "hold", "none", ["none"]
    elif state in ("trust_review_required", "locked"):
        actions = ["attempt trusted local workflow", f"stop at {state}"]
        plan = "resolve trust registry or lock then rerun target workflow"
        decision, kind, targets = "revise", "trust_or_lock", ["gate", "test"]
    else:
        names = [
            _token(item.get("name") or "check", "check")
            for item in checks
            if isinstance(item, dict) and item.get("status") != "passed"
        ]
        actions = ["run registered local checks", "stop on first failure"]
        plan = f"repair failed checks ({','.join(names[:8]) or 'unknown'}) then rerun target workflow"
        decision, kind, targets = "revise", "check_failed", ["test", "gate"]
    return actions, {
        "decision": decision,
        "failure_kind": kind,
        "update_targets": targets,
        "regression_test": "tests/test_feedback_packet.py",
        "rollback_path": "discard draft packet; keep review_packet stop",
        "next_plan_input": plan,
    }


def draft_feedback_from_target_receipt(
    receipt: dict[str, Any],
    *,
    intake: dict[str, Any] | None = None,
    producer: str = "fde-target-workflow",
    observed_at: str | None = None,
) -> dict[str, Any]:
    """Build a hold/revise draft from a target-workflow receipt.

    Metadata digests/refs only — no absolute paths or raw tool output.
    """
    if not isinstance(receipt, dict):
        raise ValueError("receipt must be a JSON object")
    intake = intake or {}
    return_path = intake.get("return_path")
    if isinstance(return_path, dict):
        if return_path.get("kind") != "feedback_packet":
            raise ValueError("intake.return_path.kind must be feedback_packet")
        if return_path.get("schema") != SCHEMA_VERSION:
            raise ValueError(f"intake.return_path.schema must be {SCHEMA_VERSION}")

    workflow_id = _token(receipt.get("workflow_id") or "workflow", "workflow-unknown")
    workflow_ref = _receipt_ref(f"receipt:workflow:{workflow_id}")
    manifest_digest = str(receipt.get("manifest_digest") or "")
    checks = receipt.get("checks") if isinstance(receipt.get("checks"), list) else []
    actions, act = _next_step(str(receipt.get("state") or "blocked"), checks)
    evidence = [workflow_ref]
    if DIGEST.fullmatch(manifest_digest):
        evidence.append(_receipt_ref(f"receipt:manifest:{manifest_digest[:64]}"))
    evidence += [_check_evidence(item) for item in checks[:16] if isinstance(item, dict)]
    scope = _prose(intake.get("scope"), "target-workflow", 200)
    owner = _prose(intake.get("owner"), "unspecified", 120)
    goal = _prose(intake.get("goal") or "complete local checks and stop at review packet", "local verification", 900)

    packet = {
        "schema_version": SCHEMA_VERSION,
        "feedback_id": _token(f"feedback-draft-{workflow_id}", "feedback-draft-unknown"),
        "source_run_id": _token(f"run-{workflow_id}", "run-unknown"),
        "producer": _token(producer, "fde-target-workflow"),
        "consumer": "fde",
        "observed_at": observed_at or datetime.now().astimezone().isoformat(timespec="seconds"),
        "plan": {
            "hypothesis": f"local checks for {scope} under owner {owner}",
            "expected_effect": goal,
            "verification_plan": [
                "execute trusted target workflow checks",
                "validate draft with fde_feedback_packet",
            ],
        },
        "do": {"actions": actions, "changed_artifacts": []},
        "check": {
            "outcome": "met" if act["decision"] == "hold" else "not_met",
            "evidence": evidence,
            "human_review": "pending",
        },
        "act": act,
        "boundaries": {"external_actions_performed": False, "human_gate_required": True},
        "provenance": {
            "source_refs": [workflow_ref, {"kind": "source", "ref": "docs/feedback-loop-packet.md"}]
        },
    }
    errors = validate_feedback_packet(packet)
    if errors:
        raise ValueError(f"draft failed validation: {errors[0]}")
    return packet


def _adoption_errors(packet: dict[str, Any], approved: set[str]) -> list[str]:
    """採用には、FDE が承認した packet の digest と、人間レビューの承認が要る。"""
    check = packet.get("check")
    boundaries = packet.get("boundaries")
    review = check.get("human_review") if isinstance(check, dict) else None
    errors = []
    if feedback_packet_sha256(packet) not in approved:
        errors.append("act/decision: adopt requires FDE approval context")
    if review == "rejected":
        errors.append("act/decision: adopt conflicts with rejected human review")
    gated = isinstance(boundaries, dict) and boundaries.get("human_gate_required") is True
    if gated and review != "approved":
        errors.append("act/decision: adopt requires approved human review")
    return errors


def _update_target_errors(failure_kind: Any, targets: list[Any]) -> list[str]:
    if failure_kind == "none":
        return [] if targets == ["none"] else ['act/update_targets: failure_kind none requires ["none"]']
    if "none" in targets:
        return ["act/update_targets: none is only valid when failure_kind is none"]
    if not any(target in UPDATE_TARGETS for target in targets):
        return ["act/update_targets: canonical target is required"]
    return []


def _is_blank(value: Any) -> bool:
    return isinstance(value, str) and not value.strip()


def validate_feedback_packet(
    packet: dict[str, Any], *, approved_packet_sha256: set[str] | None = None
) -> list[str]:
    errors = common.packet_errors("fde_feedback_packet.v1", packet)
    if not common.is_json_value(packet):
        return errors
    if common.has_surrogate(packet):
        errors.append("<root>: invalid Unicode surrogate")
    observed_at = packet.get("observed_at")
    if isinstance(observed_at, str) and not common.is_rfc3339(observed_at):
        errors.append("observed_at: invalid date-time")
    act = packet.get("act")
    if isinstance(act, dict):
        if act.get("decision") == "adopt":
            errors += _adoption_errors(packet, approved_packet_sha256 or set())
        if _is_blank(act.get("failure_kind")):
            errors.append("act/failure_kind: non-empty content is required")
        if isinstance(act.get("update_targets"), list):
            errors += _update_target_errors(act.get("failure_kind"), act["update_targets"])
    for field in ("feedback_id", "source_run_id", "producer"):
        if _is_blank(packet.get(field)):
            errors.append(f"{field}: non-empty content is required")
    return errors


def _draft_from_files(receipt_path: Path, manifest_path: Path | None) -> dict[str, Any]:
    receipt = common.load_object(receipt_path, MAX_FEEDBACK_PACKET_BYTES)
    intake = None
    if manifest_path is not None:
        intake = common.load_object(manifest_path, MAX_FEEDBACK_PACKET_BYTES).get("intake")
        if intake is not None and not isinstance(intake, dict):
            raise ValueError("manifest.intake must be an object")
    return draft_feedback_from_target_receipt(receipt, intake=intake)


def _write_packet(path: Path, packet: dict[str, Any]) -> None:
    target = path.expanduser().resolve()
    if not target.is_relative_to(Path.cwd().resolve()):
        raise ValueError("--write path must stay under the current working directory")
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(target.name + ".tmp")
    temporary.write_text(json.dumps(packet, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(target)


def _report(packet: dict[str, Any], errors: list[str], mode: str) -> dict[str, Any]:
    """秘密や個人のパスを含む packet の識別子は、出力に写さない。"""
    sensitive = ("secret-like content", "personal path", "Unicode surrogate")
    shown = {} if any(word in error for error in errors for word in sensitive) else packet
    feedback_id = shown.get("feedback_id")
    act = shown.get("act")
    id_ok = isinstance(feedback_id, str) and 1 <= len(feedback_id) <= 128
    return {
        "overall": "error" if errors else "ok",
        "schema_version": SCHEMA_VERSION if shown.get("schema_version") == SCHEMA_VERSION else None,
        "feedback_id": feedback_id if id_ok else None,
        "external_actions_performed": False,
        "errors": errors,
        "mode": mode,
        "act_decision": act.get("decision") if isinstance(act, dict) else None,
    }


def _input_error(message: str) -> dict[str, Any]:
    return {
        "overall": "error",
        "schema_version": None,
        "feedback_id": None,
        "external_actions_performed": False,
        "errors": [message],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="Existing fde.feedback.v1 packet to validate (read-only).")
    parser.add_argument(
        "--from-receipt", type=Path, help="Target workflow receipt to draft a hold/revise feedback packet from."
    )
    parser.add_argument(
        "--manifest", type=Path, help="Optional target workflow manifest for intake.goal/owner/return_path."
    )
    parser.add_argument("--write", type=Path, help="Optional path to write a drafted packet (metadata-only JSON).")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    if bool(args.input) == bool(args.from_receipt):
        result = _input_error("ValueError: exactly one of --input or --from-receipt is required")
    else:
        try:
            if args.from_receipt:
                packet = _draft_from_files(args.from_receipt, args.manifest)
                if args.write is not None:
                    _write_packet(args.write, packet)
            else:
                packet = common.load_object(args.input, MAX_FEEDBACK_PACKET_BYTES)
            mode = "draft" if args.from_receipt else "validate"
            result = _report(packet, validate_feedback_packet(packet), mode)
        except (OSError, ValueError, RecursionError) as error:
            result = _input_error(f"{type(error).__name__}: invalid feedback input")
    print(json.dumps(result, indent=2) if args.json else "\n".join(result["errors"]) or "PASS")
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
