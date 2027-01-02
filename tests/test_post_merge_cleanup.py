from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from samples import git

from scripts import post_merge_cleanup as cleanup
from scripts.post_merge_cleanup import evaluate

GITHUB_URL = "https://github.com/acme/demo.git"
DONE = "feature/done"


@pytest.fixture(autouse=True)
def offline_gh(monkeypatch) -> None:
    """手元の gh のログインや通信に左右されないよう、gh は既定で失敗させる。"""
    real_run = subprocess.run

    def run(args, *rest, **kwargs):
        if args[0] == "gh":
            return subprocess.CompletedProcess(args, 1, "", "")
        return real_run(args, *rest, **kwargs)

    monkeypatch.setattr(subprocess, "run", run)


def commit(repo: Path, name: str) -> None:
    (repo / name).write_text(f"{name}\n", encoding="utf-8")
    git(repo, "add", name)
    git(repo, "commit", "-m", name)


@pytest.fixture(scope="session")
def templates(tmp_path_factory) -> Path:
    """git の起動は遅いので、よく使う状態を 1 回だけ作り、試験ごとに複製する。

    merged:   feature/done を main に統合した後
    squashed: feature/squashed を main に squash merge した後 (祖先の関係が無い)
    remote:   origin.git と、feature/done を持つ local。seed の main は統合済みで、まだ送っていない
    """
    base = tmp_path_factory.mktemp("templates")
    start = base / "merged/repo"
    git(base, "init", "--template=", "-b", "main", str(start))
    commit(start, "README.md")
    squashed = base / "squashed/repo"
    shutil.copytree(start, squashed)
    git(start, "checkout", "-b", DONE)
    commit(start, "feature.txt")
    git(start, "checkout", "main")

    remote = base / "remote"
    git(base, "clone", "--bare", "--template=", str(start), str(remote / "origin.git"))
    for name in ("seed", "local"):
        git(remote, "clone", "--template=", "origin.git", name)
        git(remote / name, "config", "remote.origin.url", "../origin.git")
    git(remote / "local", "branch", DONE, f"origin/{DONE}")
    git(remote / "seed", "merge", "--no-ff", f"origin/{DONE}", "-m", "merge")

    git(start, "merge", "--no-ff", DONE, "-m", "merge")

    git(squashed, "checkout", "-b", "feature/squashed")
    commit(squashed, "feature.txt")
    git(squashed, "checkout", "main")
    git(squashed, "merge", "--squash", "feature/squashed")
    git(squashed, "commit", "-m", "squash")
    return base


@pytest.fixture
def merged(templates, tmp_path) -> Path:
    return shutil.copytree(templates / "merged", tmp_path / "merged", symlinks=True) / "repo"


@pytest.fixture
def squashed(templates, tmp_path) -> Path:
    return shutil.copytree(templates / "squashed", tmp_path / "squashed", symlinks=True) / "repo"


@pytest.fixture
def remote(templates, tmp_path) -> Path:
    return shutil.copytree(templates / "remote", tmp_path / "remote", symlinks=True)


@pytest.fixture
def github_origin(squashed, remote) -> Path:
    """origin の URL は GitHub、実体は手元の bare。統合の証拠が無い枝を 1 つ持つ。"""
    git(squashed, "remote", "add", "origin", GITHUB_URL)
    git(squashed, "config", f"url.{remote / 'origin.git'}.insteadOf", GITHUB_URL)
    return squashed


@pytest.fixture
def fake_gh(monkeypatch):
    """`gh pr list` だけを差し替え、問い合わせの引数を記録する。"""
    real_run = cleanup._run

    def install(answer) -> list[list[str]]:
        queries = []

        def run(args, **kwargs):
            if args[:3] != ["gh", "pr", "list"]:
                return real_run(args, **kwargs)
            queries.append(args)
            code, records = answer(args[args.index("--head") + 1])
            return subprocess.CompletedProcess(args, code, json.dumps(records), "")

        monkeypatch.setattr(cleanup, "_run", run)
        return queries

    return install


@pytest.fixture
def without_gh(monkeypatch) -> None:
    real_run = subprocess.run

    def run(args, *rest, **kwargs):
        if args[0] == "gh":
            raise FileNotFoundError(2, "No such file or directory", "gh")
        return real_run(args, *rest, **kwargs)

    monkeypatch.setattr(subprocess, "run", run)


def branches(repo: Path) -> list[str]:
    return git(repo, "for-each-ref", "--format=%(refname:short)", "refs/heads").splitlines()


def resolve_base(repo: Path) -> str:
    return cleanup._resolve_base_ref(repo, cleanup._refs(repo))


def test_check_reports_merged_branch_without_deleting(merged) -> None:
    result = evaluate(apply=False, cwd=merged)
    assert result["overall"] == "error"
    assert DONE in result["residue"]["merged_local_branches"]
    assert DONE in branches(merged)


def test_apply_deletes_merged_branch(merged) -> None:
    result = evaluate(apply=True, cwd=merged)
    assert result["overall"] == "ok"
    assert result["residue"]["merged_local_branches"] == []
    assert result["external_actions_performed"] is True
    assert branches(merged) == ["main"]


def test_protected_branches_are_not_deleted(merged) -> None:
    protected = "release-please--branches--main--components--demo"
    git(merged, "branch", protected)
    result = evaluate(apply=True, cwd=merged)
    assert protected not in result["residue"]["merged_local_branches"]
    assert protected in branches(merged)


def test_checked_out_merged_branch_is_reported(merged) -> None:
    git(merged, "checkout", DONE)
    result = evaluate(apply=False, cwd=merged)
    assert result["overall"] == "error"
    assert result["residue"]["checked_out_merged_branch"] == DONE
    assert any("switch" in error for error in result["errors"])


def test_detached_head_is_not_reported_as_a_branch(merged) -> None:
    """`git branch --merged` は detached HEAD を枝のような行で出す。それを拾わないこと。"""
    git(merged, "checkout", "--detach")
    assert evaluate(apply=False, cwd=merged)["residue"]["merged_local_branches"] == [DONE]


def test_ci_checkout_without_local_main_uses_origin_main(remote) -> None:
    """PR の CI の checkout には refs/heads/main が無いことが多い。"""
    local = remote / "local"
    git(local, "checkout", DONE)
    git(local, "branch", "-D", "main")
    result = evaluate(apply=False, cwd=local)
    assert result["overall"] == "ok", result
    assert result["base_ref"] == "refs/remotes/origin/main"
    assert result["residue"]["merged_local_branches"] == []


def test_remote_default_branch_precedes_main_guess(merged) -> None:
    git(merged, "branch", "master")
    git(merged, "update-ref", "refs/remotes/origin/main", "main")
    git(merged, "update-ref", "refs/remotes/origin/master", "master")
    git(merged, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/master")
    assert resolve_base(merged) == "refs/heads/master"


def test_local_default_branch_is_used_when_ahead_of_origin(merged) -> None:
    git(merged, "update-ref", "refs/remotes/origin/main", "main~1")
    git(merged, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
    assert resolve_base(merged) == "refs/heads/main"
    result = evaluate(apply=False, cwd=merged)
    assert DONE in result["residue"]["merged_local_branches"]
    assert result["overall"] == "error"


def test_remote_default_branch_is_used_when_strictly_ahead(remote) -> None:
    git(remote / "seed", "push", "origin", "main")
    git(remote / "local", "fetch", "origin")
    assert resolve_base(remote / "local") == "refs/remotes/origin/main"


def test_unresolvable_origin_head_falls_back_to_main(merged) -> None:
    """origin/HEAD が別の ref を指さない時は、main と master を試す。"""
    git(merged, "update-ref", "refs/remotes/origin/HEAD", "main")
    assert resolve_base(merged) == "refs/heads/main"


@pytest.mark.parametrize("pushed", [["main"], ["main", f":{DONE}"]])
def test_apply_fetches_before_finding_merged_branches(remote, pushed) -> None:
    """手元の main が遅れ、取得で origin 側の枝が消えても、統合済みの枝を消せること。"""
    git(remote / "seed", "push", "origin", *pushed)
    result = evaluate(apply=True, cwd=remote / "local")
    assert result["overall"] == "ok", result
    assert {"action": f"git branch -D {DONE}", "ok": True, "detail": None} in result["actions"]
    assert branches(remote / "local") == ["main"]


def test_squash_merged_branch_is_residue(squashed, monkeypatch) -> None:
    head = git(squashed, "rev-parse", "feature/squashed")
    monkeypatch.setattr(cleanup, "_merged_pr_heads", lambda *_: {("feature/squashed", head)})
    residue = evaluate(apply=False, cwd=squashed)["residue"]
    assert residue["merged_local_branches"] == ["feature/squashed"]
    assert residue["squash_merged_local_branches"] == ["feature/squashed"]

    result = evaluate(apply=True, cwd=squashed)
    assert result["overall"] == "ok", result
    assert branches(squashed) == ["main"]


def test_squash_probe_accepts_only_exact_matches(github_origin, fake_gh) -> None:
    """候補ごとに origin のリポジトリへ問い合わせ、枝・commit・統合先が合う物だけを採る。"""
    oid, other = "a" * 40, "b" * 40
    records = {
        "feature/a": {"headRefName": "feature/a", "headRefOid": oid, "baseRefName": "main"},
        "feature/b": {"headRefName": "feature/b", "headRefOid": oid, "baseRefName": "main"},
        "feature/moved": {"headRefName": "feature/moved", "headRefOid": other, "baseRefName": "main"},
        "feature/release": {"headRefName": "feature/release", "headRefOid": oid, "baseRefName": "release"},
    }
    queries = fake_gh(lambda head: (0, [records[head]] if head in records else []))
    names = [*records, "feature/none"]
    heads = cleanup._merged_pr_heads(github_origin, "main", [(name, oid) for name in names])

    assert heads == {("feature/a", oid), ("feature/b", oid)}
    assert [query[query.index("--head") + 1] for query in queries] == names
    for query in queries:
        assert query[query.index("--repo") + 1] == "acme/demo"
        assert "--limit" not in query


def test_failed_squash_probe_is_not_fatal(github_origin, fake_gh) -> None:
    queries = fake_gh(lambda head: (1, []))
    result = evaluate(apply=False, cwd=github_origin)
    assert queries
    assert result["overall"] == "ok", result
    assert result["residue"]["merged_local_branches"] == []
    assert result["residue"]["squash_merged_local_branches"] == []


def test_missing_gh_does_not_stop_local_checks(merged, without_gh) -> None:
    result = evaluate(apply=False, cwd=merged)
    assert result["github_delete_branch_on_merge"]["status"] == "unavailable"
    assert DONE in result["residue"]["merged_local_branches"]
    assert not any("FileNotFoundError" in error for error in result["errors"])


def test_missing_gh_means_no_squash_evidence(github_origin, without_gh) -> None:
    result = evaluate(apply=False, cwd=github_origin)
    assert result["overall"] == "ok", result
    assert result["github_delete_branch_on_merge"]["status"] == "unavailable"
    assert result["residue"]["squash_merged_local_branches"] == []


@pytest.mark.parametrize(
    "url",
    [
        "git@" + "github.com:acme/demo.git",
        "ssh://git@" + "github.com/acme/demo",
        "https://x-access-token:example-value@" + "github.com/acme/demo.git",
    ],
)
def test_github_repo_is_read_from_every_url_form(merged, url) -> None:
    git(merged, "remote", "add", "origin", url)
    assert cleanup._github_repo_from_origin(merged) == "acme/demo"


def test_remote_prune_failure_is_fail_closed(merged, tmp_path) -> None:
    git(merged, "remote", "add", "origin", str(tmp_path / "missing.git"))
    result = evaluate(apply=False, cwd=merged)
    assert result["overall"] == "error"
    assert any("remote prune" in error for error in result["errors"])


def test_github_setting_query_uses_selected_cwd(tmp_path, monkeypatch) -> None:
    seen = []

    def run(args, *, cwd, **_):
        seen.append(cwd)
        return subprocess.CompletedProcess(args, 0, "true\n", "")

    monkeypatch.setattr(cleanup, "_run", run)
    assert cleanup._delete_branch_on_merge_setting(tmp_path)["enabled"] is True
    assert seen == [tmp_path]


def test_skipped_actions_are_not_external_actions(merged, monkeypatch) -> None:
    def fail(*_):
        raise RuntimeError("no resolvable base ref")

    monkeypatch.setattr(cleanup, "_resolve_base_ref", fail)
    result = evaluate(apply=True, cwd=merged)
    assert result["overall"] == "error"
    assert [action["detail"] for action in result["actions"]] == ["skipped: origin remote not configured"]
    assert result["external_actions_performed"] is False


def test_failure_receipt_keeps_only_bounded_metadata() -> None:
    secret = "github_pat_" + "a" * 40
    failed = subprocess.CompletedProcess(["git"], 128, f"host {secret}", f"https://user:{secret}@internal.example")
    summary = cleanup._failure_summary("git fetch --prune origin", failed)
    assert summary == "git fetch --prune origin failed (exit 128)"


def test_run_is_noninteractive_and_ignores_gh_repo(monkeypatch) -> None:
    seen = {}
    monkeypatch.setenv("GH_REPO", "attacker/wrong-repo")

    def run(args, **kwargs):
        seen.update(kwargs)
        raise FileNotFoundError(2, "No such file or directory", "gh")

    monkeypatch.setattr(subprocess, "run", run)
    assert cleanup._run(["gh", "api"], allow_failure=True, allow_missing=True).returncode == 127
    assert seen["stdin"] is subprocess.DEVNULL
    assert seen["timeout"] == cleanup.NETWORK_TIMEOUT_SECONDS
    assert seen["env"]["GIT_TERMINAL_PROMPT"] == "0"
    assert seen["env"]["GH_PROMPT_DISABLED"] == "1"
    assert "GH_REPO" not in seen["env"]


def test_timeout_becomes_a_bounded_failure(monkeypatch) -> None:
    def run(args, **kwargs):
        raise subprocess.TimeoutExpired(args, kwargs["timeout"])

    monkeypatch.setattr(subprocess, "run", run)
    result = cleanup._run(["git", "remote", "prune", "origin"], allow_failure=True)
    assert (result.returncode, result.stderr) == (124, "command timed out")


@pytest.mark.parametrize("allow_failure", [False, True])
def test_missing_git_always_raises(tmp_path, monkeypatch, allow_failure) -> None:
    """git が無いだけで「残りなし・正常」と報告しないこと。"""

    def run(args, **_):
        raise FileNotFoundError(2, "No such file or directory", args[0])

    monkeypatch.setattr(subprocess, "run", run)
    with pytest.raises(RuntimeError, match="executable is not available"):
        cleanup._run(["git", "status"], cwd=tmp_path, allow_failure=allow_failure)


def test_vanished_working_directory_is_not_a_missing_executable(tmp_path) -> None:
    with pytest.raises(RuntimeError, match="working directory is not available"):
        cleanup._run(["git", "status"], cwd=tmp_path / "gone", allow_failure=True, allow_missing=True)


def test_branch_held_by_linked_worktree_is_kept_and_reported(merged, tmp_path) -> None:
    git(merged, "branch", "held")
    git(merged, "worktree", "add", str(tmp_path / "wt-held"), "held")
    held = [{"branch": "held", "worktree": "wt-held"}]

    check = evaluate(apply=False, cwd=merged)
    assert check["residue"]["worktree_held_merged_branches"] == held
    assert "held" in check["residue"]["merged_local_branches"]

    result = evaluate(apply=True, cwd=merged)
    assert branches(merged) == ["held", "main"]
    assert not any(action["action"] == "git branch -D held" for action in result["actions"])
    assert "failed to delete merged local branch: held" not in result["errors"]
    assert any("linked worktree" in error and "held" in error for error in result["errors"])
    assert result["overall"] == "error"
    assert result["residue"]["worktree_held_merged_branches"] == held


def test_caller_in_linked_worktree_excludes_itself_not_the_main_one(merged, tmp_path) -> None:
    """`git worktree list` の先頭は常に main の作業ツリーなので、除外は場所の一致で決める。"""
    linked = tmp_path / "wt-caller"
    git(merged, "worktree", "add", "-b", "caller", str(linked))
    git(merged, "checkout", "-b", "held-in-main")
    held = [{"branch": "held-in-main", "worktree": "repo"}]

    check = evaluate(apply=False, cwd=linked)
    assert check["current_branch"] == "caller"
    assert check["residue"]["checked_out_merged_branch"] == "caller"
    assert check["residue"]["worktree_held_merged_branches"] == held

    result = evaluate(apply=True, cwd=linked)
    errors = result["errors"]
    assert branches(merged) == ["caller", "held-in-main", "main"]
    assert not any(action["action"] == "git branch -D held-in-main" for action in result["actions"])
    assert "failed to delete merged local branch: held-in-main" not in errors
    assert any("linked worktree" in error and "held-in-main" in error for error in errors)
    assert any("switch to" in error and "caller" in error for error in errors)
    assert not any("linked worktree" in error and "caller" in error for error in errors)
    assert result["overall"] == "error"
    assert result["residue"]["worktree_held_merged_branches"] == held
