#!/usr/bin/env python3
"""本文を含まないFDE activity evidence packetをread-onlyで検証する。"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fde_common as common  # noqa: E402

MAX_ACTIVITY_EVIDENCE_BYTES = 128 * 1024
INPUT_ERROR_CODES = {"duplicate_json_key", "non_finite_json_number", "input_too_large"}


def load_activity_evidence(path: Path) -> dict[str, Any]:
    return common.load_object(path, MAX_ACTIVITY_EVIDENCE_BYTES)


def validate_activity_evidence(packet: dict[str, Any]) -> list[str]:
    errors = common.packet_errors("fde_activity_evidence.v1", packet)
    if not common.is_json_value(packet):
        return errors
    if common.has_surrogate(packet):
        errors.append("<root>: invalid Unicode surrogate")
    occurred_at = packet.get("occurred_at")
    if isinstance(occurred_at, str) and not common.is_rfc3339(occurred_at):
        errors.append("occurred_at: RFC 3339 date-time with timezone is required")
    return errors


def _input_error_code(error: Exception) -> str:
    if str(error) in INPUT_ERROR_CODES:
        return str(error)
    if isinstance(error, json.JSONDecodeError):
        return "invalid_json"
    return "invalid_utf8" if isinstance(error, UnicodeError) else "input_unreadable"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    packet: dict[str, Any] = {}
    try:
        packet = load_activity_evidence(args.input)
        errors = validate_activity_evidence(packet)
        overall = "blocked" if errors else "contract_valid"
    except (OSError, ValueError, RecursionError) as error:
        errors, overall = [_input_error_code(error)], "error"
    if args.json:
        result = {
            "overall": overall,
            "schema": packet.get("schema"),
            "event_id": packet.get("event_id"),
            "external_actions_performed": False,
            "errors": errors,
        }
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    else:
        print("\n- ".join([overall, *errors]))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
