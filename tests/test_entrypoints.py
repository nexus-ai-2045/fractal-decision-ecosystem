"""全コマンドを本物のプロセスとして、ファイルの指定と `-m` の両方で起動する。"""

from __future__ import annotations

import json
import subprocess
import sys

import pytest
from samples import ROOT, write_json

COMMANDS = {
    "adr_next": ([], 0, None),
    "fde_activity_evidence": (["--input", "{input}", "--json"], 1, "errors"),
    "fde_contact_packet": (["--input", "examples/contact_packet.json", "--json"], 0, "gate"),
    "fde_feedback_packet": (["--input", "{input}", "--json"], 1, "errors"),
    "fde_route_failure_check": ([], 0, "enum_count"),
    "fde_target_workflow": (["status", "{input}"], 1, "failure_stage"),
    "fde_task_manager": (["{input}", "--json"], 0, "selected"),
    "fde_team_plan": (["--input", "examples/team_plan.json", "--json"], 0, "kind"),
    "fde_workflow_check": ([], 0, "workflow"),
    "no_transport_contact_check": (["--json"], 0, "transport_adapter_approved"),
    "post_merge_cleanup": (["--json", "--cwd", "{folder}"], 1, "residue"),
    "pr_body_hygiene_check": (["--title", "t", "--body", "clean", "--json"], 0, "findings"),
    "pr_review_signal_check": (["--pr-json", "{input}", "--json"], 0, "checks_success"),
}


def test_every_command_is_listed() -> None:
    assert set(COMMANDS) == {item.stem for item in (ROOT / "scripts").glob("*.py")} - {"fde_common"}


@pytest.mark.parametrize("as_module", [False, True])
@pytest.mark.parametrize("name", COMMANDS)
def test_command_runs_as_a_process(tmp_path, name, as_module) -> None:
    args, code, key = COMMANDS[name]
    places = {"input": write_json(tmp_path / "input.json", {"tasks": []}), "folder": tmp_path}
    command = ["-m", f"scripts.{name}"] if as_module else [f"scripts/{name}.py"]
    result = subprocess.run(
        [sys.executable, *command, *(item.format(**places) for item in args)],
        cwd=ROOT,
        capture_output=True,
        encoding="utf-8",
    )
    assert (result.returncode, result.stderr) == (code, "")
    if key is None:
        assert result.stdout.startswith("ADR-")
    else:
        assert key in json.loads(result.stdout)
