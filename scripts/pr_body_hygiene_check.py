#!/usr/bin/env python3
"""PR タイトル/本文に含まれる PII・ローカル絶対パスを検査する。

squash merge の commit には PR 本文がそのまま写る。手元の pre-push hook はこの commit に
効かないので、merge より前に PR 本文の段階で検査する。

検出対象:
    - Windows / macOS / Linux のローカル絶対パス
    - 許可リスト外のメールアドレスと `Co-authored-by:` trailer
    - 環境変数 PR_HYGIENE_DENYLIST (カンマ区切り) の文字列
    - release PR の README 確認欄の欠け

検出した値そのものは出力せず、"***" に置き換えて報告する。
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path

_REST = r"(?P<rest>/[^\s`'\"]*)?"
LOCAL_PATHS = (
    ("windows local path", re.compile(r"(?P<prefix>[A-Za-z]:\\+Users\\+)[^\\\s]+(?P<rest>\\[^\s`'\"]*)?")),
    ("windows local path", re.compile(r"(?P<prefix>[A-Za-z]:/+Users[/]+)[^/\s]+" + _REST)),
    ("macOS local path", re.compile(r"(?P<prefix>/Users[/])[A-Za-z0-9._-]+" + _REST)),
    ("linux local path", re.compile(r"(?P<prefix>/home[/])[A-Za-z0-9._-]+" + _REST)),
)
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
CO_AUTHOR = re.compile(r"(?i)co-authored-by:\s*.+?\s*<(?P<email>[^>]+)>\s*")
ALLOWED_EMAILS = {"noreply@github.com", "noreply@nexus-ai.local", "redacted@example.invalid"}

RELEASE_TITLE = re.compile(r"(?i)^chore\(main\):\s*release\s+.+\s+\d+\.\d+\.\d+")
README_REVIEW = re.compile(r"(?im)^\s*readme_review\s*:\s*complete\s*$")
README_CHANGE = re.compile(r"(?im)^\s*readme_change\s*:\s*(changed|not-needed)\s*$")
README_REASON = re.compile(r"(?im)^\s*readme_reason\s*:\s*\S.*$")

Finding = tuple[int, str, str]  # 行番号, 種類, 伏せた値


def _is_allowed_email(email: str) -> bool:
    email = email.strip().lower()
    return email in ALLOWED_EMAILS or email.endswith("@users.noreply.github.com")


def _mask_email(email: str) -> str:
    domain = email.partition("@")[1:]
    return "***" + "".join(domain)


def _mask_path(match: re.Match[str]) -> str:
    separator = "\\" if "\\" in match["prefix"] else "/"
    return f"{match['prefix']}***{separator + '...' if match['rest'] else ''}"


def _line_findings(line: str, denylist: Sequence[str]) -> Iterator[tuple[str, str]]:
    for label, pattern in LOCAL_PATHS:
        for match in pattern.finditer(line):
            yield label, _mask_path(match)
    for email in EMAIL.findall(line):
        if not _is_allowed_email(email):
            yield "disallowed email address", _mask_email(email)
    trailer = CO_AUTHOR.fullmatch(line.strip())
    if trailer and not _is_allowed_email(trailer["email"]):
        yield "disallowed co-authored-by trailer", f"Co-authored-by: *** <{_mask_email(trailer['email'])}>"
    for handle in denylist:
        if handle.lower() in line.lower():
            yield "denylisted personal handle", "***"


def _split(raw: str | Sequence[str] | None, separator: str) -> list[str]:
    items = re.split(separator, raw) if isinstance(raw, str) else raw or []
    return [item.strip() for item in items if item.strip()]


def _release_findings(body: str, changed_files: list[str]) -> Iterator[Finding]:
    change = README_CHANGE.search(body)
    if not README_REVIEW.search(body):
        yield 1, "missing release README review marker", "readme_review: complete"
    if not change:
        yield 1, "missing release README change marker", "readme_change: changed | not-needed"
    if not README_REASON.search(body):
        yield 1, "missing release README review reason", "readme_reason: ***"
    if change and change[1] == "changed" and "README.md" not in changed_files:
        yield 1, "release README change missing from diff", "README.md"


def evaluate(
    title: str | None,
    body: str | None,
    denylist: Sequence[str] | None = None,
    head_ref: str | None = None,
    changed_files: str | Sequence[str] | None = None,
) -> dict[str, object]:
    """PR タイトル/本文を検査する。1 行目は title、2 行目以降が body になる。"""
    title, body = title or "", body or ""
    handles = _split(denylist, ",")
    findings: list[Finding] = [
        (number, label, masked)
        for number, line in enumerate(f"{title}\n{body}".splitlines(), start=1)
        for label, masked in _line_findings(line, handles)
    ]
    if RELEASE_TITLE.search(title) or (head_ref or "").startswith("release-please--branches--"):
        files = [name.replace("\\", "/") for name in _split(changed_files, r"[\n,]+")]
        findings += _release_findings(body, files)
    return {
        "overall": "error" if findings else "ok",
        "findings": [{"line": n, "label": label, "masked": masked} for n, label, masked in sorted(findings)],
    }


def _resolve(value: str | None, file: str | None, variable: str, stdin: bool = False) -> str:
    """引数、ファイル、標準入力、環境変数の順に探す。"""
    if value is not None:
        return value
    if file:
        return Path(file).read_text(encoding="utf-8", errors="replace")
    return sys.stdin.read() if stdin else os.environ.get(variable, "")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="PR タイトル/本文の PII・ローカルパス検査")
    add: Callable = parser.add_argument
    add("--title", help="PR タイトル (省略時は環境変数 PR_HYGIENE_TITLE)")
    add("--body", help="PR 本文 (省略時は --body-file / --stdin / 環境変数 PR_HYGIENE_BODY)")
    add("--body-file", help="PR 本文を読み込む file path")
    add("--stdin", action="store_true", help="標準入力から PR 本文を読み込む")
    add("--head-ref", help="PR head branch (省略時は環境変数 PR_HYGIENE_HEAD_REF)")
    add("--changed-files", help="PR差分 file 一覧。改行またはcomma区切り")
    add("--changed-files-file", help="PR差分 file 一覧を読み込む file path")
    add("--json", action="store_true", help="結果を JSON で出力する")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    result = evaluate(
        _resolve(args.title, None, "PR_HYGIENE_TITLE"),
        _resolve(args.body, args.body_file, "PR_HYGIENE_BODY", args.stdin),
        denylist=os.environ.get("PR_HYGIENE_DENYLIST", ""),
        head_ref=_resolve(args.head_ref, None, "PR_HYGIENE_HEAD_REF"),
        changed_files=_resolve(args.changed_files, args.changed_files_file, "PR_HYGIENE_CHANGED_FILES"),
    )
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"PR BODY HYGIENE CHECK {'FAILED' if result['findings'] else 'OK'}")
        for finding in result["findings"]:
            print(f"- line {finding['line']}: {finding['label']}: {finding['masked']}")
    return 1 if result["findings"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
