import io
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# 手元の git 設定に左右されず、リポジトリごとの設定も要らないようにする。
os.environ |= {
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_SYSTEM": os.devnull,
    # 裏で動く自動の片付けは、試験がリポジトリを複製している途中にファイルを消すことがある。
    "GIT_CONFIG_COUNT": "2",
    "GIT_CONFIG_KEY_0": "maintenance.auto",
    "GIT_CONFIG_VALUE_0": "false",
    "GIT_CONFIG_KEY_1": "gc.auto",
    "GIT_CONFIG_VALUE_1": "0",
    **{f"GIT_{role}_NAME": "Test" for role in ("AUTHOR", "COMMITTER")},
    **{f"GIT_{role}_EMAIL": "test@example.invalid" for role in ("AUTHOR", "COMMITTER")},
}


@pytest.fixture
def cli(monkeypatch, capsys):
    """コマンドの main() を同じプロセスで動かし、(終了コード, 標準出力) を返す。

    プロセスとしての起動は test_entrypoints.py が全コマンドで確かめる。
    """

    def run(module, *args, stdin=""):
        monkeypatch.setattr(sys, "argv", [module.__file__, *map(str, args)])
        monkeypatch.setattr(sys, "stdin", io.StringIO(stdin))
        capsys.readouterr()
        code = module.main()
        return code, capsys.readouterr().out

    return run
