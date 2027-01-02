"""PR の題名・本文の検査と、レビューの合図の分類。"""

from __future__ import annotations

import json
from pathlib import PureWindowsPath

import pytest
from samples import LINUX_PATH, MAC_PATH, ROOT, write_json

from scripts import pr_body_hygiene_check as hygiene
from scripts import pr_review_signal_check as signals

WINDOWS_LINE = f"- `python {PureWindowsPath('C:/', 'Users', 'alice', 'projects', 'check.py')}`"
TRAILER = "Co-authored-by: example-handle <someone@example.com>"
CLEAN = """## 検証
- `python -m pytest -q`
- https://github.com/acme/demo/pull/1

Co-authored-by: Example Bot <12345+example-bot@users.noreply.github.com>"""
RELEASE = {
    "title": "chore(main): release demo 0.2.0",
    "head_ref": "release-please--branches--main--components--demo",
}


def labels(result: dict) -> set[str]:
    assert (result["overall"] == "error") is bool(result["findings"])
    return {finding["label"] for finding in result["findings"]}


@pytest.mark.parametrize(
    ("line", "label", "hidden", "shown"),
    [
        (WINDOWS_LINE, "windows local path", "alice", "***"),
        (f"- `python {MAC_PATH}`", "macOS local path", "alice", "***"),
        (f"- `python {LINUX_PATH}`", "linux local path", "alice", "***"),
        (TRAILER, "disallowed co-authored-by trailer", "someone", "***@example.com"),
        ("requested by example-handle in DMs", "denylisted personal handle", "example-handle", "***"),
    ],
)
def test_personal_values_are_found_and_masked(line, label, hidden, shown) -> None:
    result = hygiene.evaluate("title", f"## 概要\n{line}", denylist=["example-handle"])
    output = json.dumps(result, ensure_ascii=False)
    assert label in labels(result)
    assert hidden not in output
    assert shown in output


@pytest.mark.parametrize(
    "body", [CLEAN, "no denylist configured here", "Co-authored-by: Example <noreply@nexus-ai.local>"]
)
def test_clean_text_passes(body) -> None:
    assert labels(hygiene.evaluate("chore: add a check", body, denylist=[])) == set()


@pytest.mark.parametrize(
    ("marks", "files", "expected"),
    [
        (None, "CHANGELOG.md\n", {"review marker", "change marker", "review reason"}),
        ("changed", "CHANGELOG.md\n", {"change missing from diff"}),
        ("changed", "README.md\nCHANGELOG.md\n", set()),
        ("not-needed", "CHANGELOG.md\n", set()),
    ],
)
def test_release_pr_needs_a_readme_review(marks, files, expected) -> None:
    body = f"readme_review: complete\nreadme_change: {marks}\nreadme_reason: 説明済み" if marks else "- update"
    found = labels(hygiene.evaluate(RELEASE["title"], body, head_ref=RELEASE["head_ref"], changed_files=files))
    assert {label.split("README ")[1] for label in found} == expected


def test_ordinary_pr_needs_no_readme_review() -> None:
    result = hygiene.evaluate("docs: improve README", "本文", head_ref="docs/readme", changed_files="README.md\n")
    assert labels(result) == set()


def test_hygiene_cli_reads_environment_file_and_stdin(tmp_path, cli, monkeypatch) -> None:
    monkeypatch.delenv("PR_HYGIENE_DENYLIST", raising=False)
    body = tmp_path / "body.txt"
    body.write_text(TRAILER, encoding="utf-8")
    code, output = cli(hygiene, "--title", "t", "--body-file", body, "--json")
    assert (code, json.loads(output)["overall"]) == (1, "error")
    assert "someone" not in output

    assert cli(hygiene, "--title", "t", "--stdin", stdin=WINDOWS_LINE)[0] == 1
    assert cli(hygiene, "--title", "chore: clean", "--body", "no secrets here")[0] == 0

    monkeypatch.setenv("PR_HYGIENE_TITLE", "Fix bug")
    monkeypatch.setenv("PR_HYGIENE_BODY", WINDOWS_LINE)
    code, output = cli(hygiene)
    assert code == 1
    assert "windows local path" in output
    assert "alice" not in output


REVIEWED_BY_BOTS = {
    "reviews": [
        {"author": {"login": "cursor"}, "body": "Cursor Bugbot チェックは未実行のため自動レビューシグナルをスキップしました。"},
        {"author": {"login": "chatgpt-codex-connector"}, "body": "### Codex Review"},
    ],
    "comments": [{"author": {"login": "cursor"}, "body": "Bugbot is not enabled for your account."}],
    "statusCheckRollup": [
        {"name": "Cursor Approval Agent", "status": "COMPLETED", "conclusion": "SUCCESS"},
        {"name": "tests", "status": "COMPLETED", "conclusion": "SUCCESS"},
    ],
}


def test_green_checks_are_not_a_review(tmp_path, cli) -> None:
    source = write_json(tmp_path / "pr.json", REVIEWED_BY_BOTS)
    code, output = cli(signals, "--pr-json", source, "--json")
    result = json.loads(output)
    assert code == 0
    assert result["overall"] == "ok"
    assert result["checks_success"] is True
    assert result["cursor_bugbot"] == "disabled"
    assert result["automated_review_coverage"] == "insufficient"
    assert result["human_review_required"] is True
    assert result["do_not_treat_check_success_as_review_approval"] is True

    code, output = cli(signals, "--pr-json", source, "--json", "--require-human-review")
    assert code == 1
    assert json.loads(output)["errors"] == ["human review is required before treating this PR as reviewed"]


def test_hygiene_workflow_runs_on_edits_and_passes_text_through_the_environment() -> None:
    text = (ROOT / ".github/workflows/pr-hygiene.yml").read_text(encoding="utf-8")
    assert "types: [opened, edited, synchronize, reopened]" in text
    assert "fetch-depth: 2" in text
    script = text.split("run: |")[1]
    assert "python scripts/pr_body_hygiene_check.py --changed-files-file changed-files.txt" in script
    assert "${{" not in script
    for name in ("TITLE", "BODY", "HEAD_REF"):
        assert f"PR_HYGIENE_{name}: ${{{{ github.event.pull_request." in text


@pytest.mark.parametrize("key", ["reviews", "comments"])
@pytest.mark.parametrize("item", ["human review required", None, ["human review required"]])
def test_unreadable_review_is_an_error(tmp_path, cli, key, item) -> None:
    source = write_json(tmp_path / "pr.json", {"reviews": [], "comments": [], "statusCheckRollup": [], key: [item]})
    for options in ([], ["--require-human-review"]):
        code, output = cli(signals, "--pr-json", source, "--json", *options)
        result = json.loads(output)
        assert (code, result["overall"], result["human_review_required"]) == (1, "error", True)
        assert f"{key} contains an unreadable item" in result["errors"]
