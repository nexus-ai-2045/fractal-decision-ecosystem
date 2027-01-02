#!/usr/bin/env python3
"""Post-merge cleanup: prune stale refs, delete merged local branches, prune worktrees.

This is the executable closeout step for merge residue. Skill/docs explain the
procedure; this script is the authority that can actually clean.

Default mode is check-only (no mutation). Pass --apply to perform cleanup.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
from pathlib import Path
from typing import NamedTuple

# このファイルは 1 本だけで動く。ほかのリポジトリが単独で呼ぶので、共通部品に頼らない。
ROOT = Path(__file__).resolve().parents[1]
NETWORK_TIMEOUT_SECONDS = 15
PROTECTED_BRANCH = re.compile(r"(?:main|master)$|release-please|cursor/setup-dev-environment")
GITHUB_REMOTE = re.compile(
    r"(?:https://(?:[^/\s]+@)?github\.com/|git@github\.com:|ssh://git@github\.com/)"
    r"([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?"
)
NO_BASE_REF = (
    "no resolvable base ref (tried local main/master and origin/main|master); "
    "CI must checkout with fetch-depth that includes the base branch tip"
)
ENABLE_BRANCH_DELETION = (
    "Enable GitHub Automatically delete head branches (Settings → General → Pull Requests), or: "
    "gh api -X PATCH repos/{owner}/{repo} -f delete_branch_on_merge=true"
)

Result = subprocess.CompletedProcess[str]


def _run(
    args: list[str], *, cwd: Path = ROOT, allow_failure: bool = False, allow_missing: bool = False
) -> Result:
    """外部コマンドを、非対話・時間上限つきで 1 回動かす。

    `allow_failure` は非ゼロの終了を、`allow_missing` は実行ファイルが無いことを許す。
    git が無いだけで「残りなし」と報告しないよう、後者は gh の確認だけに付ける。
    `GH_REPO` は落とし、必ず `cwd` のリポジトリを見る。
    """
    environment = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GH_PROMPT_DISABLED": "1"}
    environment.pop("GH_REPO", None)
    try:
        result = subprocess.run(
            args,
            cwd=cwd,
            encoding="utf-8",
            errors="replace",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            stdin=subprocess.DEVNULL,
            timeout=NETWORK_TIMEOUT_SECONDS,
            env=environment,
            check=False,
        )
    except FileNotFoundError as exc:
        # cwd が消えた時も同じ例外になる。取り違えると、無いリポジトリを正常と報告する。
        missing_executable = exc.filename == args[0]
        if not (allow_missing and missing_executable):
            subject = "executable" if missing_executable else "working directory"
            raise RuntimeError(f"{args[0]}: {subject} is not available") from exc
        result = subprocess.CompletedProcess(args, 127, "", f"{args[0]}: not installed")
    except subprocess.TimeoutExpired:
        result = subprocess.CompletedProcess(args, 124, "", "command timed out")
    if result.returncode != 0 and not allow_failure:
        raise RuntimeError(_failure_summary(" ".join(args), result))
    return result


def _failure_summary(operation: str, result: Result) -> str:
    """子プロセスの出力には秘密や手元のパスが混ざりうるので、終了コードだけを残す。"""
    return f"{operation} failed (exit {result.returncode})"


def _try_git(cwd: Path, *args: str) -> Result:
    return _run(["git", *args], cwd=cwd, allow_failure=True)


def _git_lines(cwd: Path, *args: str, operation: str | None = None) -> list[str]:
    result = _try_git(cwd, *args)
    if result.returncode != 0:
        raise RuntimeError(_failure_summary(operation or " ".join(["git", *args]), result))
    return result.stdout.splitlines()


class Ref(NamedTuple):
    short: str  # 同じ名前の tag があると heads/ が付く
    oid: str
    target: str  # origin/HEAD が指す先


def _refs(cwd: Path) -> dict[str, Ref]:
    """手元の枝と origin の枝を 1 回にまとめて読む。"""
    lines = _git_lines(
        cwd,
        *("for-each-ref", "--format=%(refname) %(refname:short) %(objectname) %(symref)"),
        *("refs/heads", "refs/remotes/origin"),
        operation="git for-each-ref refs/heads",
    )
    return {name: Ref(*fields) for name, *fields in (line.split(" ") for line in lines)}


def _is_ancestor(cwd: Path, ancestor: str, descendant: str) -> bool:
    return _try_git(cwd, "merge-base", "--is-ancestor", ancestor, descendant).returncode == 0


def _short_ref_name(ref: str) -> str:
    return re.sub(r"^refs/(?:heads/|remotes/origin/|remotes/)", "", ref)


def _resolve_base_ref(cwd: Path, refs: dict[str, Ref]) -> str:
    """統合先の ref を返す。

    既定ブランチの名前は origin/HEAD、main、master の順に決める。手元の枝が取得済みの
    先端より遅れていれば、取得済みの先端を使う。CI の PR checkout には手元の main が無い。
    """
    head = refs.get("refs/remotes/origin/HEAD")
    for name in [_short_ref_name(head.target)] if head and head.target else ["main", "master"]:
        local, remote = f"refs/heads/{name}", f"refs/remotes/origin/{name}"
        if local in refs and remote in refs:
            differs = refs[local].oid != refs[remote].oid
            return remote if differs and _is_ancestor(cwd, local, remote) else local
        if local in refs or remote in refs:
            return local if local in refs else remote
    raise RuntimeError(NO_BASE_REF)


def _has_origin(cwd: Path) -> bool:
    return "origin" in _git_lines(cwd, "remote")


def _github_repo_from_origin(cwd: Path) -> str | None:
    # url.*.insteadOf の書き換えを避けるため、保存された URL を先に読む。
    url = _try_git(cwd, "config", "--local", "--get", "remote.origin.url").stdout.strip()
    url = url or _try_git(cwd, "remote", "get-url", "origin").stdout.strip()
    match = GITHUB_REMOTE.fullmatch(url)
    return match[1] if match else None


def _merged_pr_heads(
    cwd: Path, base_branch: str, candidates: list[tuple[str, str]] | None = None
) -> set[tuple[str, str]]:
    """squash merge の証拠がある (枝, commit) を返す。

    件数の上限で漏れないよう、候補ごとに問い合わせる。gh が無い・認証が無い・失敗した時は
    「証拠なし」とし、削除の対象にしない。
    """
    repo = _github_repo_from_origin(cwd) if candidates else None
    if repo is None:
        return set()
    heads: set[tuple[str, str]] = set()
    for name, oid in candidates or []:
        query = ["gh", "pr", "list", "--repo", repo, "--state", "merged", "--head", name]
        query += ["--base", base_branch, "--json", "headRefName,headRefOid,baseRefName"]
        result = _run(query, cwd=cwd, allow_failure=True, allow_missing=True)
        try:
            records = json.loads(result.stdout) if result.returncode == 0 else []
        except json.JSONDecodeError:
            continue
        expected = {"headRefName": name, "headRefOid": oid, "baseRefName": base_branch}
        for record in records if isinstance(records, list) else []:
            if isinstance(record, dict) and expected.items() <= record.items():
                heads.add((name, oid))
    return heads


def _merged_local_branches(
    cwd: Path, base_ref: str, refs: dict[str, Ref]
) -> tuple[list[str], set[str]]:
    """統合済みの枝すべてと、そのうち squash merge された枝を返す。"""
    base = _short_ref_name(base_ref)

    def deletable(name: str) -> bool:
        return name not in ("", base, base_ref) and not PROTECTED_BRANCH.match(name)

    # `git branch --merged` は detached HEAD を枝のように出すので、ref だけを列挙する。
    merged = {
        name
        for name in _git_lines(
            cwd,
            *("for-each-ref", "--format=%(refname:short)", "--merged", base_ref, "refs/heads/"),
            operation=f"git branch --merged {base_ref}",
        )
        if deletable(name)
    }
    candidates = [
        (ref.short, ref.oid)
        for name, ref in refs.items()
        if name.startswith("refs/heads/") and ref.short not in merged and deletable(ref.short)
    ]
    squashed = {name for name, _ in _merged_pr_heads(cwd, base, candidates)} if candidates else set()
    return sorted(merged | squashed), squashed


def _stale_remote_refs(cwd: Path) -> list[str]:
    if not _has_origin(cwd):
        return []
    # 出力の例: * [would prune] origin/feature/x
    lines = _git_lines(cwd, "remote", "prune", "origin", "--dry-run")
    found = (line.rsplit("origin/", 1)[-1].strip() for line in lines if "prune" in line and "origin/" in line)
    return [f"origin/{ref}" for ref in found if ref]


def _worktrees(cwd: Path) -> tuple[list[str], dict[str, str]]:
    """消えた作業ツリーのパスと、ほかの作業ツリーが使用中の {枝: ディレクトリ名} を返す。

    呼び出し元の作業ツリーは checked_out_merged_branch が扱うので、後者から除く。
    報告に個人のパスを残さないよう、後者はディレクトリ名だけにする。
    """
    pruneable: list[str] = []
    held: dict[str, str] = {}
    location = ""
    for line in _git_lines(cwd, "worktree", "list", "--porcelain"):
        key, _, value = line.partition(" ")
        if key == "worktree":
            location = value.strip()
        elif key == "prunable":
            pruneable.append(location)
        elif key == "branch" and Path(location).resolve() != cwd.resolve():
            held[value.strip().removeprefix("refs/heads/")] = Path(location).name
    return pruneable, held


def _delete_branch_on_merge_setting(cwd: Path) -> dict[str, object]:
    query = ["gh", "api", "repos/{owner}/{repo}", "--jq", ".delete_branch_on_merge"]
    result = _run(query, cwd=cwd, allow_failure=True, allow_missing=True)
    if result.returncode != 0:
        detail = _failure_summary("gh api delete_branch_on_merge", result)
        return {"checked": False, "enabled": None, "status": "unavailable", "detail": detail}
    enabled = result.stdout.strip().lower() == "true"
    return {
        "checked": True,
        "enabled": enabled,
        "status": "ok" if enabled else "disabled",
        "detail": None if enabled else "GitHub Automatically delete head branches is off",
    }


def _actions_were_performed(actions: list[dict[str, object]]) -> bool:
    return any(not str(action["detail"]).startswith("skipped:") for action in actions)


def evaluate(*, apply: bool = False, cwd: Path | None = None) -> dict[str, object]:
    actions: list[dict[str, object]] = []
    try:
        return _evaluate_body(apply=apply, root=cwd or ROOT, actions=actions)
    except Exception as exc:  # 何が起きても JSON で止まり、正常とは報告しない
        return {
            "overall": "error",
            "external_actions_performed": _actions_were_performed(actions),
            "apply": apply,
            "errors": [f"{type(exc).__name__}: {exc}"],
            "residue": {
                "merged_local_branches": [],
                "worktree_held_merged_branches": [],
                "squash_merged_local_branches": [],
                "stale_remote_refs": [],
                "pruneable_worktrees": [],
                "checked_out_merged_branch": None,
            },
            "actions": actions,
            "github_delete_branch_on_merge": {"checked": False, "enabled": None, "status": "unavailable"},
            "base_branch": None,
            "current_branch": None,
            "recommended_human_action": None,
        }


def _evaluate_body(*, apply: bool, root: Path, actions: list[dict[str, object]]) -> dict[str, object]:
    def act(name: str, *command: str) -> bool:
        """変更を 1 つ実行し、成否を記録する。"""
        result = _try_git(root, *(command or name.split()[1:]))
        ok = result.returncode == 0
        actions.append({"action": name, "ok": ok, "detail": None if ok else _failure_summary(name, result)})
        return ok

    fetch = "git fetch --prune origin"
    if apply and not _has_origin(root):
        actions.append({"action": fetch, "ok": True, "detail": "skipped: origin remote not configured"})
    elif apply and not act(fetch):
        raise RuntimeError(f"{fetch} failed")

    current = _run(["git", "branch", "--show-current"], cwd=root).stdout.strip() or "HEAD"
    refs = _refs(root)
    base_ref = _resolve_base_ref(root, refs)
    base = _short_ref_name(base_ref)
    merged, squash_merged = _merged_local_branches(root, base_ref, refs)
    stale = _stale_remote_refs(root)
    pruneable, held_by_worktree = _worktrees(root)
    github_setting = _delete_branch_on_merge_setting(root)
    checked_out = current if current in merged else None
    held = [{"branch": name, "worktree": held_by_worktree[name]} for name in merged if name in held_by_worktree]

    errors: list[str] = []
    switch_first = f"switch to {base} before deleting checked-out merged branch: {checked_out}"
    if checked_out and not apply:
        errors.append(switch_first)
    if apply:
        for branch in list(merged):
            if branch == checked_out:
                errors.append(switch_first)
                continue
            if branch in held_by_worktree:
                continue
            # 統合は base_ref に対して証明済み。`-d` は HEAD と upstream しか見ず、
            # 手元の main が遅れていると拒否するので `-D` を使う。
            if act(f"git branch -D {branch}", "branch", "-D", branch):
                merged.remove(branch)
                squash_merged.discard(branch)
            else:
                errors.append(f"failed to delete merged local branch: {branch}")
        if act("git worktree prune", "worktree", "prune", "-v"):
            pruneable, _ = _worktrees(root)
        else:
            errors.append("git worktree prune failed")
    for item in held:
        errors.append(
            f"merged branch is held by linked worktree {item['worktree']}: {item['branch']} "
            "(remove the worktree first; this script never removes worktrees)"
        )
    if merged or stale or pruneable:
        errors.append("post-merge cleanup residue remains")

    return {
        "overall": "error" if errors else "ok",
        "external_actions_performed": _actions_were_performed(actions),
        "apply": apply,
        "base_branch": base,
        "base_ref": base_ref,
        "current_branch": current,
        "errors": errors,
        "residue": {
            "merged_local_branches": merged,
            "worktree_held_merged_branches": held,
            "squash_merged_local_branches": sorted(squash_merged),
            "stale_remote_refs": stale,
            "pruneable_worktrees": pruneable,
            "checked_out_merged_branch": checked_out,
        },
        "actions": actions,
        "github_delete_branch_on_merge": github_setting,
        "recommended_human_action": None if github_setting["enabled"] else ENABLE_BRANCH_DELETION,
    }


def _print_text(result: dict[str, object]) -> None:
    print(f"POST-MERGE CLEANUP {'APPLY' if result['apply'] else 'CHECK'} {result['overall'].upper()}")
    for key in (
        "merged_local_branches",
        "worktree_held_merged_branches",
        "stale_remote_refs",
        "pruneable_worktrees",
    ):
        print(f"{key}: {result['residue'][key]}")
    print(f"github_delete_branch_on_merge: {result['github_delete_branch_on_merge']['status']}")
    for error in result["errors"]:
        print(f"- {error}")
    if result["recommended_human_action"]:
        print(f"human_action: {result['recommended_human_action']}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Perform fetch --prune, delete merged local branches, and worktree prune.",
    )
    parser.add_argument("--cwd", type=Path, help="Repository root to clean (default: this package root).")
    args = parser.parse_args()
    result = evaluate(apply=args.apply, cwd=args.cwd)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        _print_text(result)
    return 0 if result["overall"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
