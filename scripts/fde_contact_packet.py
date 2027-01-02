#!/usr/bin/env python3
"""Validate FDE AI contact packets without approving transport implementation."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fde_common as common  # noqa: E402

MAX_CONTACT_PACKET_BYTES = 64 * 1024
DATE_TIMES = ("consent/expiry", "data_boundary/human_approved_at")
BLOCK_IF_MISSING = (
    "packet_id",
    "identity/verification_method",
    "consent/consent_scope",
    "data_boundary/ttl",
    "data_boundary/checksum",
    "data_boundary/human_approved_at",
    "safety/replay_protection",
    "safety/transport_adapter_status",
)


def _get(packet: dict[str, Any], path: str) -> Any:
    current: Any = packet
    for part in path.split("/"):
        current = current.get(part) if isinstance(current, dict) else None
    return current


def validate_contact_packet(packet: dict[str, Any]) -> list[str]:
    errors = common.packet_errors("fde_contact_packet.v1", packet)
    if not common.is_json_value(packet):
        return errors
    for path in DATE_TIMES:
        value = _get(packet, path)
        if isinstance(value, str) and not common.is_rfc3339(value):
            errors.append(f"{path}: invalid date-time")
    if _get(packet, "safety/transport_adapter_status") not in (None, "unapproved"):
        errors.append("safety/transport_adapter_status: only unapproved is allowed in FDE package")
    if _get(packet, "closure/next_contact_allowed") is True:
        errors.append("closure/next_contact_allowed: true is not allowed while transport is unapproved")
    return errors


def _result(errors: list[str], reasons: list[str], packet: dict[str, Any]) -> dict[str, Any]:
    """欠けのない packet でも、送信の経路は承認していないので contact_action は常に止める。"""
    shown = {} if errors else packet
    return {
        "overall": "error" if errors else "ok",
        "schema_version": shown.get("schema_version"),
        "packet_id": shown.get("packet_id"),
        "gate": "blocked" if errors else "review_ready",
        "contact_action": "blocked",
        "transport_adapter_approved": False,
        "external_actions_performed": False,
        "blocked_reasons": reasons,
        "errors": errors,
    }


def evaluate_contact_packet(packet: dict[str, Any]) -> dict[str, Any]:
    """Return schema + gate result. Never performs contact or transport."""
    errors = validate_contact_packet(packet)
    reasons = []
    for path in BLOCK_IF_MISSING:
        value = _get(packet, path)
        if value is None or (isinstance(value, str) and not value.strip()):
            reasons.append(f"missing:{path.rsplit('/', 1)[-1]}")
    if _get(packet, "safety/transport_adapter_status") != "unapproved":
        reasons.append("transport_adapter_not_unapproved")
    reasons.append("schema_invalid" if errors else "transport_unapproved_contact_blocked")
    return _result(errors, reasons, packet)


def _text(result: dict[str, Any]) -> str:
    lines = [f"FDE CONTACT PACKET {result['overall'].upper()}"]
    lines += [f"{key}: {result[key]}" for key in ("gate", "contact_action")]
    lines += ["transport_adapter_approved: false", "external_actions_performed: false"]
    lines += [f"- blocked: {reason}" for reason in result["blocked_reasons"]]
    lines += [f"- error: {error}" for error in result["errors"]]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = evaluate_contact_packet(common.load_object(args.input, MAX_CONTACT_PACKET_BYTES))
    except (OSError, ValueError, RecursionError) as error:
        result = _result([f"{type(error).__name__}: invalid contact input"], ["invalid_input"], {})
    print(json.dumps(result, indent=2) if args.json else _text(result))
    return 0 if result["overall"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
