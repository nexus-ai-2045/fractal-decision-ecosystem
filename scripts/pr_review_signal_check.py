#!/usr/bin/env python3
"""PR review signals をCI成功と人間レビューから分離して分類する。"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

BUGBOT_DISABLED = (
    "bugbot_free_tier_disabled_upsell",
    "bugbot is not enabled",
    "bugbot チェックは未実行",
    "自動レビューシグナルをスキップ",
)
HUMAN_REVIEW_REQUIRED = ("人間レビューが必要", "human review", "human_review_required")


def _list(payload: dict[str, Any], key: str) -> list[Any]:
    value = payload.get(key)
    return value if isinstance(value, list) else []


def _items(payload: dict[str, Any], key: str) -> list[dict[str, Any]]:
    return [item for item in _list(payload, key) if isinstance(item, dict)]


def _body(item: dict[str, Any]) -> str:
    return item["body"] if isinstance(item.get("body"), str) else ""


def _is_codex_review(item: dict[str, Any]) -> bool:
    author = item.get("author")
    login = author.get("login") if isinstance(author, dict) else None
    return login == "chatgpt-codex-connector" or "Codex Review" in _body(item)


def evaluate(payload: dict[str, Any], require_human_review: bool = False) -> dict[str, Any]:
    reviews = _items(payload, "reviews")
    text = "\n".join(map(_body, [*reviews, *_items(payload, "comments")])).lower()
    bugbot_disabled = any(word in text for word in BUGBOT_DISABLED)
    # 読めないレビューは中身を確かめられないので、人間の確認へ回す。
    errors = [
        f"{key} contains an unreadable item"
        for key in ("reviews", "comments")
        if len(_items(payload, key)) != len(_list(payload, key))
    ]
    human_review_required = (
        bool(errors) or bugbot_disabled or any(word in text for word in HUMAN_REVIEW_REQUIRED)
    )
    codex_commented = any(map(_is_codex_review, reviews))

    checks = _items(payload, "statusCheckRollup")
    passed = [c for c in checks if (c.get("status"), c.get("conclusion")) == ("COMPLETED", "SUCCESS")]
    cursor_checks = sorted(c["name"] for c in passed if str(c.get("name")).startswith("Cursor "))

    if require_human_review and human_review_required:
        errors.append("human review is required before treating this PR as reviewed")
    return {
        "overall": "error" if errors else "ok",
        "external_actions_performed": False,
        "checks_success": len(passed) == len(checks),
        "cursor_checks_success": cursor_checks,
        "cursor_bugbot": "disabled" if bugbot_disabled else "not_disabled_or_not_seen",
        "codex_review_signal": "commented" if codex_commented else "not_seen",
        "automated_review_coverage": "insufficient" if human_review_required else "available",
        "human_review_required": human_review_required,
        "do_not_treat_check_success_as_review_approval": bool(cursor_checks) or codex_commented,
        "errors": errors,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pr-json", type=Path, required=True, help="gh pr view --json output")
    parser.add_argument("--require-human-review", action="store_true", help="人間レビュー必須状態なら非zeroにする")
    parser.add_argument("--json", action="store_true", help="JSONで出力する")
    args = parser.parse_args(argv)

    payload = json.loads(args.pr_json.read_text(encoding="utf-8"))
    result = evaluate(payload, require_human_review=args.require_human_review)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"PR REVIEW SIGNAL CHECK {result['overall'].upper()}")
        print(f"checks_success: {str(result['checks_success']).lower()}")
        print(f"automated_review_coverage: {result['automated_review_coverage']}")
        print(f"human_review_required: {str(result['human_review_required']).lower()}")
        for error in result["errors"]:
            print(f"- {error}")
    return 0 if result["overall"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
