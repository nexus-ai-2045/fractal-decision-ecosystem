#!/usr/bin/env python3
"""Check AI contact contract hardening without approving transport implementation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = "ai-contact-safety-contract.md"
SCHEMA = "schemas/fde_contact_packet.v1.schema.json"
VALIDATOR = "scripts/fde_contact_packet.py"

REQUIRED_CONTRACT_TERMS = (
    "contact packet schema 候補",
    "contact_packet:",
    "packet_id:",
    "verification_method:",
    "consent_scope:",
    "ttl:",
    "checksum:",
    "human_approved_at:",
    "replay_protection:",
    "transport_adapter_status: unapproved",
    "contact は `blocked`",
    "transport adapter は未承認",
    SCHEMA,
    "fde.contact_packet.v1",
    VALIDATOR,
)
PINNED = {
    ("schema_version",): ("fde.contact_packet.v1", "schema_version const must be fde.contact_packet.v1"),
    ("safety", "transport_adapter_status"): (
        "unapproved",
        "schema must pin transport_adapter_status to unapproved",
    ),
    ("closure", "next_contact_allowed"): (False, "schema must pin closure.next_contact_allowed to false"),
}
TRANSPORT_TERMS = (
    "BluetoothSocket",
    "navigator.bluetooth",
    "wifiDirect",
    "WiFiDirect",
    "createRfcommSocket",
    "p2p_connect",
    "cloud_relay_send",
    "nearbyConnection",
)
CODE_PATTERNS = ("*.py", "*.ps1", "*.html", "*.toml")


def _const(schema: dict[str, Any], path: tuple[str, ...]) -> Any:
    for key in path:
        schema = schema.get("properties", {}).get(key, {})
    return schema.get("const")


def _schema_errors(path: Path) -> list[str]:
    if not path.exists():
        return [f"{SCHEMA} is missing"]
    try:
        schema = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        return [f"contact schema unreadable: {type(error).__name__}"]
    return [
        f"contact {message}"
        for keys, (value, message) in PINNED.items()
        if json.dumps(_const(schema, keys)) != json.dumps(value)
    ]


def _transport_errors(root: Path) -> list[str]:
    errors = []
    # suffix で選ぶと、`.py` のような拡張子だけの名前を見逃す。
    for path in sorted(item for item in root.rglob("*") if any(map(item.match, CODE_PATTERNS))):
        if {".git", "__pycache__"} & set(path.parts) or path == Path(__file__).resolve():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        name = path.relative_to(root).as_posix()
        errors += [
            f"{name}: transport implementation term is not approved: {term}"
            for term in TRANSPORT_TERMS
            if term in text
        ]
    return errors


def evaluate(root: Path = ROOT) -> dict[str, object]:
    contract = root / CONTRACT
    found = contract.exists()
    text = contract.read_text(encoding="utf-8") if found else ""
    errors = [] if found else [f"{CONTRACT} is missing"]
    errors += [f"AI contact contract missing required term: {x}" for x in REQUIRED_CONTRACT_TERMS if x not in text]
    errors += _schema_errors(root / SCHEMA)
    if not (root / VALIDATOR).exists():
        errors.append(f"{VALIDATOR} is missing")
    errors += _transport_errors(root)
    return {
        "overall": "error" if errors else "ok",
        "external_actions_performed": False,
        "errors": errors,
        "transport_adapter_approved": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    args = parser.parse_args()
    result = evaluate()
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"FDE NO-TRANSPORT CONTACT CHECK {result['overall'].upper()}")
        print("external_actions_performed: false\ntransport_adapter_approved: false")
        for error in result["errors"]:
            print(f"- {error}")
    return 0 if result["overall"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
