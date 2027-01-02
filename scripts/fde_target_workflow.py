#!/usr/bin/env python3
"""対象repoの登録済みlocal checksをreview packetまで実行する。

`trusted-targets.json` に登録した remote・commit・tree・引数・script の digest がすべて
一致した時だけ実行し、人間のレビューが要る所で必ず止まる。
"""

from __future__ import annotations

import argparse
import contextlib
import ctypes
import hashlib
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
import uuid
from collections.abc import Iterator
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fde_common as common  # noqa: E402

REGISTRY = common.ROOT / "trusted-targets.json"
PYTHON = {"python", "python.exe", "python3", "py"}
FORBIDDEN_WORDS = ("gh pr create", "git merge", "discord send", "visibility", " release", " publish", " send")
STALE_LOCK_SECONDS = 600


def _digest(value: Any) -> str:
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode()).hexdigest()


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _check_argv(argv: list[str], root: Path) -> None:
    """対象 repo の scripts/ にある Python だけを許す。"""
    joined = " ".join(argv).lower()
    if any(word in joined for word in FORBIDDEN_WORDS):
        raise ValueError("forbidden action")
    command, *args = argv
    if Path(command).name.lower() not in PYTHON or any(item.startswith("@") for item in argv):
        raise ValueError("command not registered")
    if not args or args[0].startswith("-"):
        raise ValueError("command not registered")
    script = (root / args[0]).resolve()
    if not script.is_relative_to(root) or script.parent.name != "scripts" or not script.is_file():
        raise ValueError("script not registered")
    if any("=" in item and item.split("=", 1)[0].isidentifier() for item in args[1:]):
        raise ValueError("environment prefix forbidden")


def load_manifest(path: Path, *, target_repo: Path | None = None) -> dict[str, Any]:
    data = _read_json(path)
    if not common.is_valid(common.load_schema("fde_target_workflow.v1"), data):
        raise ValueError("invalid manifest schema")
    # schema の `$` は末尾の改行を許す。ファイル名に使う ID なので、ここで全体を照合する。
    if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,63}", data["workflow_id"]):
        raise ValueError("unsafe workflow id")
    root = Path(data["repo_root"])
    if data["repo_root"] == "${TARGET_REPO}":
        if target_repo is None:
            raise ValueError("target repo required")
        root = target_repo
    root = root.resolve()
    if not root.is_dir():
        raise ValueError("repo root invalid")
    if len({check["name"] for check in data["checks"]}) != len(data["checks"]):
        raise ValueError("duplicate check name")
    for check in data["checks"]:
        _check_argv(check["argv"], root)
    digest = _digest({"manifest": data, "resolved_repo": str(root)})
    return {**data, "repo_root_resolved": str(root), "manifest_digest": digest}


def _git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=root,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        check=False,
        timeout=10,
    )
    return result.stdout.strip() if result.returncode == 0 else ""


def _attest(manifest: dict[str, Any]) -> dict[str, Any] | None:
    root = Path(manifest["repo_root_resolved"])
    target = _read_json(REGISTRY)["targets"][manifest["target_id"]]
    head, tree = _git(root, "rev-parse", "HEAD"), _git(root, "rev-parse", "HEAD^{tree}")
    if (_git(root, "remote", "get-url", "origin"), head, tree) != (
        target["remote"],
        target["head"],
        target["tree"],
    ):
        return None
    if _git(root, "status", "--porcelain"):
        return None
    hashes = {}
    for check in manifest["checks"]:
        script = (root / check["argv"][1]).read_bytes()
        hashes[check["name"]] = hashlib.sha256(script).hexdigest()
    trusted = {name: (item["argv"], item["script_sha256"]) for name, item in target["commands"].items()}
    if trusted != {check["name"]: (check["argv"], hashes[check["name"]]) for check in manifest["checks"]}:
        return None
    return {
        "registry_id": target["registry_id"],
        "base_commit": target["base_commit"],
        "head": head,
        "tree": tree,
        "script_hashes": hashes,
    }


def _verify_trust(manifest: dict[str, Any]) -> dict[str, Any] | None:
    """登録と一致すれば証明を返す。確かめられない時は、理由を問わず信頼しない。"""
    try:
        return _attest(manifest)
    except Exception:
        return None


def _write_atomic(path: Path, payload: dict[str, Any]) -> None:
    descriptor, name = tempfile.mkstemp(dir=path.parent, prefix=".receipt-", suffix=".tmp")
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(payload, stream, sort_keys=True)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def _alive(pid: int) -> bool:
    if os.name == "nt":
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.OpenProcess(0x1000, False, pid)
        if not handle:
            return False
        try:
            exit_code = ctypes.c_ulong()
            found = kernel32.GetExitCodeProcess(handle, ctypes.byref(exit_code))
            return bool(found) and exit_code.value == 259  # STILL_ACTIVE
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def _terminate(process: subprocess.Popen[bytes]) -> bool:
    """子プロセスを孫まで止める。Windows で孫まで止められなければ False を返す。"""
    tree_stopped = True
    if os.name == "nt":
        taskkill = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32/taskkill.exe"
        command = [str(taskkill), "/F", "/T", "/PID", str(process.pid)]
        try:
            killed = subprocess.run(
                command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False, timeout=5
            )
            tree_stopped = killed.returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            tree_stopped = False
        if not tree_stopped:
            process.kill()
    else:
        with contextlib.suppress(OSError):
            os.killpg(process.pid, signal.SIGKILL)
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()
    return tree_stopped


def _run(argv: list[str], cwd: str, timeout: float) -> tuple[int, bytes, str, int]:
    """終了コード、出力、状態、かかったミリ秒を返す。"""
    windows = os.name == "nt"
    start = time.monotonic()
    process = subprocess.Popen(
        [sys.executable, *argv[1:]],
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        start_new_session=not windows,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if windows else 0,
    )
    try:
        output, _ = process.communicate(timeout=timeout)
        code, status = process.returncode, "failed" if process.returncode else "passed"
    except subprocess.TimeoutExpired as error:
        code, output = 124, error.output or b""
        status = "timeout" if _terminate(process) else "failed"
    return code, output, status, round((time.monotonic() - start) * 1000)


def _is_stale(lock: Path) -> bool:
    try:
        return not _alive(int(json.loads(lock.read_text())["pid"]))
    except Exception:
        return time.time() - lock.stat().st_mtime > STALE_LOCK_SECONDS


@contextlib.contextmanager
def _locked(lock: Path) -> Iterator[bool]:
    """同じ workflow の同時実行を防ぐ。持ち主のいない古い lock は捨てる。"""
    if lock.exists() and _is_stale(lock):
        lock.unlink()
    try:
        descriptor = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        yield False
        return
    try:
        now = time.time()
        owner = {"pid": os.getpid(), "nonce": uuid.uuid4().hex, "started_at": now, "expires_at": now + 900}
        with os.fdopen(descriptor, "w") as stream:
            json.dump(owner, stream)
            stream.flush()
            os.fsync(stream.fileno())
        yield True
    finally:
        lock.unlink(missing_ok=True)


def _passed_before(receipt: Path, manifest: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """同じ manifest で前に通った検査を、check の digest ごとに返す。"""
    try:
        old = json.loads(receipt.read_text())
        if old.get("manifest_digest") != manifest["manifest_digest"]:
            return {}
        return {item["check_digest"]: item for item in old["checks"] if item.get("status") == "passed"}
    except Exception:
        return {}


def _run_checks(manifest: dict[str, Any], passed: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """検査を順に動かし、最初の失敗で止める。"""
    receipts = []
    for check in manifest["checks"]:
        digest = _digest(check)
        if digest in passed:
            receipts.append(passed[digest])
            continue
        code, output, status, duration = _run(
            check["argv"], manifest["repo_root_resolved"], check["timeout_seconds"]
        )
        receipts.append(
            {
                "name": check["name"],
                "check_digest": digest,
                "status": status,
                "exit_code": code,
                "duration_ms": duration,
                "output_digest": hashlib.sha256(output).hexdigest(),
            }
        )
        if status != "passed":
            break
    return receipts


def _stopped(workflow_id: str, state: str) -> dict[str, Any]:
    return {"workflow_id": workflow_id, "state": state, "external_actions_performed": False, "checks": []}


def run_workflow(manifest: dict[str, Any], *, state_root: Path, resume: bool = False) -> dict[str, Any]:
    workflow_id = manifest["workflow_id"]
    trust = _verify_trust(manifest)
    if not trust:
        return {
            "schema": "fde.target_workflow_trust_stop.v1",
            "workflow_id": workflow_id,
            "state": "trust_review_required",
            "checks": [],
            "executed": False,
            "external_actions_performed": False,
        }
    state_root = state_root.resolve()
    state_root.mkdir(parents=True, exist_ok=True)
    lock, receipt = state_root / f"{workflow_id}.lock", state_root / f"{workflow_id}.json"
    if not all(item.resolve().is_relative_to(state_root) for item in (lock, receipt)):
        raise ValueError("state path escape")
    with _locked(lock) as acquired:
        if not acquired:
            return _stopped(workflow_id, "locked")
        checks = _run_checks(manifest, _passed_before(receipt, manifest) if resume else {})
        ok = len(checks) == len(manifest["checks"]) and checks[-1]["status"] == "passed"
        payload = {
            "schema": "fde.target_workflow_receipt.v1",
            "workflow_id": workflow_id,
            "manifest_digest": manifest["manifest_digest"],
            "trust_attestation": trust,
            "evidence_integrity": "local_unsealed_consistency",
            "state": "human_review_required" if ok else "blocked",
            "approval_gate": "review_packet",
            "checks": checks,
            "expected_check_count": len(manifest["checks"]),
            "implementation_residue": "none" if ok else "check_failed",
            "operation_residue": "human_review_required" if ok else "retry_required",
            "external_public_residue": "approval_gated",
            "external_actions_performed": False,
        }
        _write_atomic(receipt, payload)
        return payload


def read_status(manifest: dict[str, Any], *, state_root: Path) -> dict[str, Any]:
    """保存した受領書を、今の manifest と登録に照らして返す。"""
    path = state_root / f"{manifest['workflow_id']}.json"
    if not path.exists():
        return _stopped(manifest["workflow_id"], "not_started")
    receipt = json.loads(path.read_text())
    if not common.is_valid(common.load_schema("fde_target_workflow_receipt.v1"), receipt):
        raise ValueError("invalid receipt schema")
    if any(receipt[key] != manifest[key] for key in ("workflow_id", "manifest_digest")):
        raise ValueError("receipt binding failed")
    if receipt["trust_attestation"] != _verify_trust(manifest):
        raise ValueError("trust consistency failed")
    return receipt


def main() -> int:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("status", "run"):
        command = commands.add_parser(name)
        command.add_argument("manifest", type=Path)
        command.add_argument("--target-repo", type=Path)
        command.add_argument("--state-root", type=Path, default=Path(".local/fde-target-workflow"))
        command.add_argument("--resume", action="store_true")
        command.add_argument("--until", choices=["review_packet"], default="review_packet")
    args = parser.parse_args()
    try:
        manifest = load_manifest(args.manifest, target_repo=args.target_repo)
        if args.command == "status":
            result = read_status(manifest, state_root=args.state_root)
        else:
            result = run_workflow(manifest, state_root=args.state_root, resume=args.resume)
    except Exception:
        result = {
            "state": "blocked",
            "failure_stage": "input_validation",
            "recoverable": True,
            "external_actions_performed": False,
            "checks": [],
        }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["state"] in {"not_started", "human_review_required"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
