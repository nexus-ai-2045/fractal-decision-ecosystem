from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

import pytest
from samples import DELETE, INTAKE, ROOT, changed, example, git, read_json, write_json
from test_task_manager import TASK

from scripts import fde_target_workflow as runner
from scripts.fde_feedback_packet import draft_feedback_from_target_receipt, validate_feedback_packet
from scripts.fde_target_workflow import load_manifest, read_status, run_workflow
from scripts.fde_task_manager import build_manager_plan

REMOTE = "https://example.invalid/trusted.git"
CHECK = {"name": "ok", "argv": ["python", "scripts/check.py"], "timeout_seconds": 30}
FAIL = {"name": "bad", "argv": ["python", "scripts/check.py", "--fail"], "timeout_seconds": 30}


@pytest.fixture(scope="session")
def target_template(tmp_path_factory) -> Path:
    """検査を 1 本持つ対象 repo。検査は動くたびに、隣の runs.txt に 1 行足す。"""
    repo = tmp_path_factory.mktemp("target") / "repo"
    (repo / "scripts").mkdir(parents=True)
    (repo / "scripts/check.py").write_text(
        "import sys, time\n"
        "open('../runs.txt', 'a').write('run\\n')\n"
        "print('PRIVATE OUTPUT')\n"
        "time.sleep(30 if '--hang' in sys.argv else 0)\n"
        "raise SystemExit('--fail' in sys.argv)\n",
        encoding="utf-8",
    )
    git(repo, "init", "--template=")
    git(repo, "add", ".")
    git(repo, "commit", "-m", "base")
    git(repo, "remote", "add", "origin", REMOTE)
    return repo


@pytest.fixture(scope="session")
def target_commit(target_template) -> list[str]:
    return git(target_template, "rev-parse", "HEAD", "HEAD^{tree}").splitlines()


class Target:
    """登録済みの対象 repo と、その manifest・登録簿・状態の置き場。"""

    def __init__(self, folder: Path, head: str, tree: str) -> None:
        self.folder, self.repo, self.state = folder, folder / "repo", folder / "state"
        self.registry, self.head, self.tree = folder / "registry.json", head, tree

    def manifest(self, *checks: dict) -> Path:
        """検査を manifest と登録簿の両方に書く。"""
        digest = hashlib.sha256((self.repo / "scripts/check.py").read_bytes()).hexdigest()
        entry = {
            "registry_id": "test-registry",
            "base_commit": self.head,
            "head": self.head,
            "tree": self.tree,
            "remote": REMOTE,
            "commands": {c["name"]: {"argv": c["argv"], "script_sha256": digest} for c in checks},
        }
        write_json(self.registry, {"schema": "fde.trusted_targets.v1", "targets": {example("target_workflow")["target_id"]: entry}})
        data = {**example("target_workflow"), "repo_root": str(self.repo), "checks": list(checks)}
        return write_json(self.folder / "manifest.json", data)

    def run(self, source: Path, **options) -> dict:
        return run_workflow(load_manifest(source), state_root=self.state, **options)

    @property
    def runs(self) -> int:
        log = self.folder / "runs.txt"
        return len(log.read_text().splitlines()) if log.exists() else 0


@pytest.fixture
def target(target_template, target_commit, tmp_path, monkeypatch) -> Target:
    shutil.copytree(target_template, tmp_path / "repo")
    result = Target(tmp_path, *target_commit)
    monkeypatch.setattr(runner, "REGISTRY", result.registry)
    return result


def load_changed(folder: Path, changes: dict) -> dict:
    """この repo 自身の script を検査に使う manifest を書き換えて読む。"""
    data = {**example("target_workflow"), "repo_root": str(ROOT)}
    data["checks"] = [{**CHECK, "argv": [sys.executable, "scripts/fde_workflow_check.py"]}]
    return load_manifest(write_json(folder / "manifest.json", changed(data, changes)))


@pytest.mark.parametrize(
    "changes",
    [
        {"schema": "fde.target_workflow.v0"},
        {"approval_gate": "merge"},
        {"checks/0/argv": "python scripts/check.py"},
        {"checks/0/timeout_seconds": DELETE},
        {"intake": DELETE},
        {"intake/return_path/schema": "fde.feedback.v0"},
        {"capabilities/network": True},
        {"capabilities/external_write": True},
        {"capabilities/git_write": True},
        {"workflow_id": "../escape"},
    ],
)
def test_manifest_schema_is_checked_first(tmp_path, changes) -> None:
    assert load_changed(tmp_path, {})
    with pytest.raises(ValueError, match="invalid manifest schema"):
        load_changed(tmp_path, changes)


@pytest.mark.parametrize(
    ("argv", "reason"),
    [
        (["gh", "pr", "create"], "forbidden action"),
        (["git", "merge", "main"], "forbidden action"),
        (["discord", "send"], "forbidden action"),
        (["gh", "repo", "edit", "--visibility", "public"], "forbidden action"),
        (["gh", "repo", "edit", "acme/demo", "--visibility=private"], "forbidden action"),
        (["python", "scripts/fde_workflow_check.py", "--Visibility", "public"], "forbidden action"),
        (["gh", "api", "-X", "PATCH", "repos/acme/demo", "-F", "private=false"], "command not registered"),
        ([sys.executable, "-c", "pass"], "command not registered"),
        ([sys.executable, "-m", "http.server"], "command not registered"),
        ([sys.executable, "@args"], "command not registered"),
        (["pwsh", "-Command", "echo x"], "command not registered"),
        (["python", "../outside.py"], "script not registered"),
        (["python", "README.md"], "script not registered"),
        (["python", "scripts/fde_workflow_check.py", "PATH=x"], "environment prefix forbidden"),
    ],
)
def test_unregistered_or_forbidden_commands_are_rejected(tmp_path, argv, reason) -> None:
    with pytest.raises(ValueError, match=reason):
        load_changed(tmp_path, {"checks/0/argv": argv})


def test_workflow_id_with_a_trailing_newline_is_rejected(tmp_path) -> None:
    with pytest.raises(ValueError, match="unsafe workflow id"):
        load_changed(tmp_path, {"workflow_id": "demo\n"})


def test_check_names_are_unique(tmp_path) -> None:
    with pytest.raises(ValueError, match="duplicate check name"):
        load_changed(tmp_path, {"checks": [CHECK, CHECK]})


def test_shipped_registry_trusts_only_the_example() -> None:
    """登録を足す時は、この試験も人が見て直す。"""
    targets = read_json(ROOT / "trusted-targets.json")["targets"]
    assert targets.keys() == {"example-target"}
    registered = targets["example-target"]
    assert registered["remote"] == "https://github.com/example/example-target.git"
    assert registered["head"] == registered["base_commit"] == "0123456789abcdef0123456789abcdef01234567"
    assert registered["tree"] == "76543210fedcba9876543210fedcba9876543210"
    checks = {check["name"]: check["argv"] for check in example("target_workflow")["checks"]}
    assert {name: command["argv"] for name, command in registered["commands"].items()} == checks


def test_example_needs_a_target_repo_and_registration(target) -> None:
    source = ROOT / "examples/target_workflow.json"
    with pytest.raises(ValueError, match="target repo required"):
        load_manifest(source)
    check = example("target_workflow")["checks"][0]
    shutil.copy(target.repo / "scripts/check.py", target.repo / check["argv"][1])
    git(target.repo, "add", ".")
    git(target.repo, "commit", "-m", "add example script")
    target.head, target.tree = git(target.repo, "rev-parse", "HEAD", "HEAD^{tree}").splitlines()
    target.manifest(check)
    loaded = load_manifest(source, target_repo=target.repo)
    assert run_workflow(loaded, state_root=target.state)["state"] == "human_review_required"


def test_run_stops_at_review_packet_with_metadata_only(target) -> None:
    source = target.manifest(CHECK)
    receipt = target.run(source)
    text = json.dumps(receipt)
    assert receipt["state"] == "human_review_required"
    assert receipt["external_public_residue"] == "approval_gated"
    assert receipt["external_actions_performed"] is False
    assert receipt["trust_attestation"]["head"] == target.head
    assert receipt["checks"][0].keys() >= {"name", "exit_code", "duration_ms", "output_digest"}
    assert "PRIVATE" not in text
    assert str(target.folder) not in text
    assert target.runs == 1
    assert read_status(load_manifest(source), state_root=target.state) == receipt


def test_plan_run_and_feedback_draft_end_on_hold(target) -> None:
    assert build_manager_plan([TASK])["selected"][0]["route"] == "target_workflow"
    receipt = target.run(target.manifest(CHECK))
    packet = draft_feedback_from_target_receipt(receipt, intake=INTAKE)
    assert validate_feedback_packet(packet) == []
    assert (packet["act"]["decision"], packet["check"]["human_review"]) == ("hold", "pending")
    assert packet["boundaries"]["external_actions_performed"] is False


def test_first_failure_stops_and_resume_skips_what_passed(target) -> None:
    source = target.manifest(CHECK, FAIL, {**CHECK, "name": "after"})
    first = target.run(source)
    assert (first["state"], target.runs) == ("blocked", 2)
    second = target.run(source, resume=True)
    assert (second["state"], target.runs) == ("blocked", 3)
    assert [check["status"] for check in second["checks"]] == ["passed", "failed"]
    assert second["operation_residue"] == "retry_required"


def test_changed_manifest_invalidates_resume(target) -> None:
    first = target.run(target.manifest(CHECK))
    second = target.run(target.manifest({**CHECK, "timeout_seconds": 31}), resume=True)
    assert first["manifest_digest"] != second["manifest_digest"]
    assert target.runs == 2


def test_hanging_check_is_stopped(target) -> None:
    hang = {"name": "slow", "argv": ["python", "scripts/check.py", "--hang"], "timeout_seconds": 0.2}
    started = time.monotonic()
    receipt = target.run(target.manifest(hang))
    assert receipt["state"] == "blocked"
    assert (receipt["checks"][0]["status"], receipt["checks"][0]["exit_code"]) == ("timeout", 124)
    assert time.monotonic() - started < 20


OLD = 2 * runner.STALE_LOCK_SECONDS


@pytest.mark.parametrize(
    ("owner", "age", "state"),
    [
        ("unreadable", 0, "locked"),
        ("unreadable", OLD, "human_review_required"),
        # 期限を過ぎていても、持ち主が動いていれば待つ。
        (json.dumps({"pid": os.getpid(), "expires_at": 0}), OLD, "locked"),
        (json.dumps({"pid": 0x7FFFFFFF}), 0, "human_review_required"),
    ],
)
def test_lock_is_kept_while_its_owner_lives(target, owner, age, state) -> None:
    source = target.manifest(CHECK)
    target.state.mkdir()
    lock = target.state / "example-runtime.lock"
    lock.write_text(owner)
    modified = time.time() - age
    os.utime(lock, (modified, modified))
    assert target.run(source)["state"] == state
    assert lock.exists() is (state == "locked")


@pytest.mark.parametrize("change", ["dirty", "remote", "head", "script", "argv", "unregistered"])
def test_any_difference_from_the_registry_stops_before_running(target, change) -> None:
    source = target.manifest(CHECK)
    if change == "dirty":
        (target.repo / "dirty.txt").touch()
    elif change == "remote":
        git(target.repo, "remote", "set-url", "origin", "https://example.invalid/wrong.git")
    elif change == "head":
        git(target.repo, "commit", "--allow-empty", "-m", "feature")
    elif change == "script":
        (target.repo / "scripts/check.py").write_text("raise SystemExit('MUST NOT RUN')", encoding="utf-8")
    elif change == "argv":
        place = f"targets/{example('target_workflow')['target_id']}/commands/ok/argv"
        write_json(target.registry, changed(read_json(target.registry), {place: [*CHECK["argv"], "--full"]}))
    else:
        write_json(target.registry, {"schema": "fde.trusted_targets.v1", "targets": {}})
    result = target.run(source)
    assert result["state"] == "trust_review_required"
    assert result["executed"] is result["external_actions_performed"] is False
    assert result["checks"] == []
    assert target.runs == 0


@pytest.mark.skipif(os.name == "nt", reason="symlink に管理者の権限が要る")
@pytest.mark.parametrize("name", ["example-runtime.json", "example-runtime.lock"])
def test_state_files_cannot_point_outside(target, name) -> None:
    source = target.manifest(CHECK)
    target.state.mkdir()
    (target.state / name).symlink_to(target.folder / "outside")
    with pytest.raises(ValueError, match="state path escape"):
        target.run(source)
    assert target.runs == 0
    assert not (target.folder / "outside").exists()


def test_status_rejects_a_forged_receipt(target, cli) -> None:
    source = target.manifest(CHECK)
    status = ("status", source, "--state-root", target.state)
    code, output = cli(runner, *status)
    assert (code, json.loads(output)["state"]) == (0, "not_started")

    target.run(source)
    receipt = target.state / "example-runtime.json"
    original = read_json(receipt)
    for changes in (
        {"trust_attestation/head": "0" * 40},
        {"manifest_digest": "0" * 64},
        {"external_actions_performed": True},
    ):
        write_json(receipt, changed(original, changes))
        code, output = cli(runner, *status)
        result = json.loads(output)
        assert (code, result["state"], result["failure_stage"]) == (1, "blocked", "input_validation")


@pytest.mark.skipif(os.name != "nt", reason="Windows の taskkill の約束")
def test_failed_taskkill_is_reported(monkeypatch) -> None:
    class Process:
        pid, killed = 12345, False

        def kill(self) -> None:
            self.killed = True

        def wait(self, timeout=None) -> int:
            return 1

    process = Process()
    monkeypatch.setattr(runner.subprocess, "run", lambda *_, **__: type("Result", (), {"returncode": 1}))
    assert runner._terminate(process) is False
    assert process.killed is True


def test_alive_tells_a_running_process_from_a_missing_one() -> None:
    assert runner._alive(os.getpid()) is True
    assert runner._alive(0x7FFFFFFF) is False
