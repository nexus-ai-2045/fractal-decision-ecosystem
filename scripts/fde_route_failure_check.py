#!/usr/bin/env python3
"""route_failure 語彙の enum 正本と文書の同期を検査する。

- 文書の `route_failure: <name>` / `route_failure=<name>` と、表の `route_failure` 列の名前は、
  schemas/fde_route_failure.v1.schema.json の enum に載っていなければならない (unknown_usage)。
- enum の各名前は、上の形か code span (`name`) で 1 回以上文書に出なければならない (dead_entry)。
  一般語の `none` は code span では区別できないので、上の形だけを数える。
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_RELPATH = "schemas/fde_route_failure.v1.schema.json"
DOC_SUFFIXES = {".md", ".yaml", ".yml"}
EXCLUDED_DIRS = {".git", ".venv", "node_modules", "__pycache__", ".local"}
GENERIC_NAMES = {"none"}

NAME = re.compile(r"[a-z0-9_]+")
# 値は区切りまで丸ごと取る。語彙の文字だけで区切ると `noneXYZ` を `none` と読み違える。
USAGE = re.compile(r"route_failure[:=][ \t]*(?P<q>[`\"'])?(?P<value>[^\s|,`\"']+)(?(q)(?P=q))")
ALTERNATIVES = re.compile(r"route_failure[:=][^\n|]*((?:\|[^\n|]+)+)")
SEPARATOR_CELL = re.compile(r":?-+:?")


def load_enum(root: Path = ROOT) -> list[str]:
    return json.loads((root / SCHEMA_RELPATH).read_text(encoding="utf-8"))["enum"]


def iter_doc_paths(root: Path = ROOT) -> list[Path]:
    """追跡中の文書を返す。git で管理していない場所では、すべての文書を返す。"""
    try:
        listed = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True, check=True).stdout
        candidates = [root / name for name in os.fsdecode(listed).split("\0") if name]
    except (subprocess.CalledProcessError, OSError):
        candidates = list(root.rglob("*"))
    return sorted(
        item
        for item in candidates
        if item.suffix in DOC_SUFFIXES
        and not EXCLUDED_DIRS & set(item.relative_to(root).parts[:-1])
        and item.is_file()
    )


def _cells(line: str) -> list[str]:
    line = line.strip()
    is_row = len(line) >= 2 and line[0] == line[-1] == "|"
    return [cell.strip() for cell in line[1:-1].split("|")] if is_row else []


def _table_usages(text: str) -> set[str]:
    """表の見出しから `route_failure` 列の位置を決め、その列だけを読む。"""
    names: set[str] = set()
    column, width, previous = -1, 0, []
    for cells in map(_cells, text.splitlines()):
        if column >= 0 and len(cells) == width:
            tokens = (token.strip("`\"'") for token in re.split(r"[\s/|,]+", cells[column]))
            names.update(token for token in tokens if NAME.fullmatch(token))
            continue
        column = -1
        is_separator = bool(cells) and all(map(SEPARATOR_CELL.fullmatch, cells))
        if is_separator and len(previous) == len(cells) and "route_failure" in previous:
            column, width = previous.index("route_failure"), len(cells)
        previous = cells
    return names


def extract_usages(text: str) -> set[str]:
    names = {match["value"] for match in USAGE.finditer(text)}
    for match in ALTERNATIVES.finditer(text):
        tokens = (part.strip().strip("`") for part in match[1].split("|"))
        names.update(token for token in tokens if NAME.fullmatch(token))
    return names | _table_usages(text)


def evaluate(root: Path = ROOT) -> dict[str, object]:
    enum = load_enum(root)
    texts = {item.relative_to(root).as_posix(): item.read_text(encoding="utf-8") for item in iter_doc_paths(root)}
    usages: dict[str, list[str]] = {}
    for relative, text in texts.items():
        for name in extract_usages(text):
            usages.setdefault(name, []).append(relative)

    errors = [f"enum duplicate: {name}" for name in sorted({n for n in enum if enum.count(n) > 1})]
    for name in sorted(usages.keys() - set(enum)):
        errors.append(f"unknown_usage: {name} (files: {', '.join(sorted(usages[name]))})")
    for name in enum:
        if name in usages:
            continue
        if name in GENERIC_NAMES:
            errors.append(
                f"dead_entry: {name} has no route_failure-prefixed usage in any doc "
                "(generic word: code span alone is not evidence)"
            )
        elif not any(f"`{name}`" in text for text in texts.values()):
            errors.append(f"dead_entry: {name} is not defined or referenced as a code span in any doc")
    return {
        "overall": "error" if errors else "ok",
        "external_actions_performed": False,
        "errors": errors,
        "enum_count": len(enum),
        "usage_names": sorted(usages),
    }


def main() -> int:
    result = evaluate()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["overall"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
