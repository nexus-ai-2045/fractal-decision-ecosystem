"""試験で共有する入力例と小さな道具。

架空の個人のパスは、公開前の検査が見本と分かるよう pathlib で組み立てる。token に見える文字列は分けて書く。
"""

from __future__ import annotations

import copy
import json
import subprocess
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DELETE = object()

WINDOWS_PATH = PureWindowsPath("C:/", "Users", "alice", "private", "session.jsonl").as_posix()
MAC_PATH = str(PurePosixPath("/", "Users", "alice", "projects", "check.py"))
LINUX_PATH = str(PurePosixPath("/", "home", "alice", "private", "trace.json"))
ROOT_PATH = "/" + "root"
UNC_PATH = "\\\\fileserver" + "\\users\\alice\\private.json"
GITHUB_TOKEN = "ghp_" + "x" * 36
PRIVATE_KEY = "-----BEGIN " + "OPENSSH PRIVATE KEY-----"


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: Any) -> Path:
    path.write_text(json.dumps(value), encoding="utf-8")
    return path


def example(name: str) -> dict[str, Any]:
    return read_json(ROOT / "examples" / f"{name}.json")


def schema(name: str) -> dict[str, Any]:
    return read_json(ROOT / "schemas" / f"{name}.schema.json")


def changed(value: Any, changes: dict[str, Any]) -> Any:
    """`a/b/0` の形の場所を書き換えた写しを返す。DELETE はその項目を消す。"""
    result = copy.deepcopy(value)
    for place, new in changes.items():
        *parents, last = [int(part) if part.isdigit() else part for part in place.split("/")]
        target = result
        for part in parents:
            target = target[part]
        if new is DELETE:
            del target[last]
        else:
            target[last] = new
    return result


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, encoding="utf-8", capture_output=True
    ).stdout.strip()


INTAKE = {
    "owner": "unit-test",
    "scope": "target workflow unit tests",
    "goal": "run local checks and stop at review packet",
    "external_boundary": "none",
    "return_path": {"kind": "feedback_packet", "schema": "fde.feedback.v1"},
}
