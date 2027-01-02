"""fde_workflow.yaml、route_failure の語彙、ADR の番号の検査。"""

from __future__ import annotations

import shutil

import pytest
from samples import ROOT, example, git, schema

from scripts import adr_next, fde_route_failure_check, fde_workflow_check
from scripts.fde_route_failure_check import SCHEMA_RELPATH, extract_usages, iter_doc_paths, load_enum

WORKFLOW = (ROOT / "fde_workflow.yaml").read_text(encoding="utf-8")
OUT_OF_ORDER = "is missing, contains unknown values, or is out of order"
DOC = "\n".join(f"`{name}`" for name in load_enum() if name != "none") + "\nroute_failure: none\n"


def test_workflow_is_a_closed_loop_that_stops_for_human_review() -> None:
    result = fde_workflow_check.evaluate()
    workflow = result["workflow"]
    assert result["errors"] == []
    assert result["external_actions_performed"] is False
    assert WORKFLOW.startswith("schema_version: fde.workflow.v4\n")
    loop = workflow["closed_loop_sequence"]
    assert loop[0] == workflow["learning_return_to"] == "goal_and_boundary"
    assert loop[-1] == "system_update"
    assert workflow["closed_loop_transitions"] == [f"{a}->{b}" for a, b in zip(loop, loop[1:] + loop[:1])]
    assert "external_approval_required" in workflow["states"]
    assert workflow["target_workflow_runner"] == {
        "manifest_schema": "fde.target_workflow.v1",
        "stop_at": "review_packet",
        "receipt": "metadata_only",
        "external_actions_performed": False,
    }


def test_workflow_gates_exist_in_this_repository() -> None:
    for gate in fde_workflow_check.CONTRACT["required_local_gates"]:
        name = {"target_workflow_runner": "fde_target_workflow"}.get(gate, gate)
        assert gate == "pytest" or (ROOT / f"scripts/{name}.py").is_file()


def test_return_packet_is_the_same_in_every_contract() -> None:
    version = schema("fde_feedback_packet.v1")["properties"]["schema_version"]["const"]
    intake = schema("fde_target_workflow.v1")["properties"]["intake"]["properties"]
    assert f"  - return_packet={version}\n" in WORKFLOW
    assert intake["return_path"]["properties"]["schema"]["const"] == version
    assert example("target_workflow")["intake"]["return_path"] == {"kind": "feedback_packet", "schema": version}
    document = (ROOT / "docs/feedback-loop-packet.md").read_text(encoding="utf-8")
    assert "--from-receipt" in document
    assert "act.decision=adopt" in document


@pytest.mark.parametrize(
    ("old", "new", "expected"),
    [
        ("  - autonomous_execution\n", "", f"delivery_lanes {OUT_OF_ORDER}"),
        ("  - regression\n", "", f"verification_layers {OUT_OF_ORDER}"),
        ("  - rollback_path\n", "", f"learning_adoption_requires {OUT_OF_ORDER}"),
        (
            "  - feedback\n  - system_update\n  - closeout",
            "  - system_update\n  - feedback\n  - closeout",
            f"states {OUT_OF_ORDER}",
        ),
        ("delivery_lanes:", "invalid yaml\ndelivery_lanes:", "invalid manifest syntax"),
        (
            "external_actions_performed: false",
            "external_actions_performed: true\n# external_actions_performed: false",
            "comments and tabs are not allowed",
        ),
        (
            "learning_return_to: goal_and_boundary",
            "learning_return_to: nowhere\nlearning_return_to: goal_and_boundary",
            "duplicate key: learning_return_to",
        ),
        ("  - pytest\n", "", f"required_local_gates {OUT_OF_ORDER}"),
        (
            "  stop_at: review_packet",
            "  stop_at: merge",
            "target_workflow_runner is missing, contains unknown values, or has invalid values",
        ),
        (
            "  receipt: metadata_only",
            "  receipt: metadata_only\n  bypass: allowed",
            "unknown mapping key in target_workflow_runner: bypass",
        ),
    ],
)
def test_changed_or_spoofed_workflow_fails_closed(tmp_path, old, new, expected) -> None:
    assert old in WORKFLOW
    target = tmp_path / "fde_workflow.yaml"
    target.write_text(WORKFLOW.replace(old, new, 1), encoding="utf-8")
    result = fde_workflow_check.evaluate(target)
    assert result["overall"] == "error"
    assert any(expected in error for error in result["errors"])


@pytest.fixture
def route_errors(tmp_path):
    """語彙の schema と文書だけを置いた場所を検査し、誤りを返す。"""
    (tmp_path / "schemas").mkdir()
    shutil.copy(ROOT / SCHEMA_RELPATH, tmp_path / SCHEMA_RELPATH)

    def check(text: str, others: dict[str, str] | None = None) -> list[str]:
        for name, content in {"doc.md": text, **(others or {})}.items():
            target = tmp_path / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
        result = fde_route_failure_check.evaluate(root=tmp_path)
        assert (result["overall"] == "error") is bool(result["errors"])
        return result["errors"]

    return check


def test_route_failure_names_match_the_documents() -> None:
    result = fde_route_failure_check.evaluate()
    names = load_enum()
    definitions = schema("fde_route_failure.v1")["x-definitions"]
    assert result["errors"] == []
    assert result["external_actions_performed"] is False
    assert len(names) == len(set(names))
    assert set(names) == set(definitions)
    assert all(item["summary"] for item in definitions.values())


def test_usages_are_read_from_prefixed_and_listed_names() -> None:
    text = (
        "- route_failure: none | fde_boot_unread\n"
        "`route_failure: fact_output_gate_missed` として扱う\n"
        "route_failure=send_path_unconfirmed\n"
    )
    assert extract_usages(text) == {"none", "fde_boot_unread", "fact_output_gate_missed", "send_path_unconfirmed"}


TABLE = "\n| rank | gate | route_failure |\n|---:|---|---|\n| 0 | {gate} | `{name}` |\n"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (DOC, []),
        (DOC + TABLE.format(gate="unregistered_gate_name", name="none"), []),
        (DOC + "route_failure: not_registered\n", ["unknown_usage: not_registered"]),
        (DOC + "route_failure: NOT_REGISTERED\n", ["unknown_usage: NOT_REGISTERED"]),
        (DOC + 'route_failure: "not_registered"\n', ["unknown_usage: not_registered"]),
        (DOC + TABLE.format(gate="user correction", name="misspelled"), ["unknown_usage: misspelled"]),
        (DOC.replace("`new_surface_blocked`", ""), ["dead_entry: new_surface_blocked"]),
        # 一般語の none は、散文や code span に出るだけでは使用と数えない。
        (DOC.replace("route_failure: none", "この項目は `none` です。"), ["dead_entry: none"]),
        (DOC.replace("route_failure: none", "route_failure: noneXYZ"), ["unknown_usage: noneXYZ", "dead_entry: none"]),
    ],
)
def test_route_failure_differences_are_reported(route_errors, text, expected) -> None:
    errors = route_errors(text)
    assert len(errors) == len(expected)
    assert all(error.startswith(start) for error, start in zip(errors, expected))


def test_nested_documents_are_scanned_but_generated_folders_are_not(route_errors) -> None:
    errors = route_errors(
        DOC,
        {
            "decisions/ADR-0001.md": "route_failure: misspelled_name\n",
            "node_modules/pkg/README.md": "route_failure: vendored_typo\n",
        },
    )
    assert len(errors) == 1
    assert errors[0].startswith("unknown_usage: misspelled_name")


def test_only_tracked_documents_are_read_in_a_git_repository(tmp_path) -> None:
    """日本語の名前も落とさない。git で管理していない場所では、すべての文書を読む。"""
    for name in ("日本語.md", "untracked.md"):
        (tmp_path / name).write_text("route_failure: none\n", encoding="utf-8")
    assert [item.name for item in iter_doc_paths(tmp_path)] == ["untracked.md", "日本語.md"]
    git(tmp_path, "init", "--template=")
    git(tmp_path, "add", "日本語.md")
    assert [item.name for item in iter_doc_paths(tmp_path)] == ["日本語.md"]


def test_adr_number_follows_the_largest_existing_one(tmp_path, capsys) -> None:
    assert adr_next.main(["--decisions-dir", str(tmp_path)]) == 0
    assert capsys.readouterr().out.strip() == "ADR-0001-short-title.md"
    for name in ("ADR-0001-first.md", "notes.md"):
        (tmp_path / name).touch()
    assert adr_next.next_adr_filename(decisions_dir=tmp_path) == "ADR-0002-short-title.md"


@pytest.mark.parametrize("is_file", [False, True])
def test_wrong_decisions_folder_stops_instead_of_restarting_at_one(tmp_path, capsys, is_file) -> None:
    target = tmp_path / "decisons"
    if is_file:
        target.touch()
    assert adr_next.main(["--decisions-dir", str(target)]) != 0
    output = capsys.readouterr()
    assert output.out == ""
    assert ("is not a directory" if is_file else "decisions directory not found") in output.err
    assert str(target) in output.err
