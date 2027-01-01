# Fractal Decision Ecosystem（FDE）

AI に任せた仕事を、「根拠のある判断」と「閉じた改善の流れ」に戻すための、考え方の文書と小さな検査プログラムです。

**開発は終了しました。** 機能の追加は予定していません。参考資料として公開しています。

## 何をするものか

AI は、根拠を確かめる、テストする、危ない操作の前で止まる、といった力を持っています。ただし、毎回そのとおりに動くとは限りません。FDE は、作業を次の順に戻して、その力が働く場面を決めます。

```text
入口 -> 作業のまとめ -> 根拠 -> 判断 -> 閉じる
```

- 事実、推測、不明を分ける
- 実装の残り、運用の残り、人の承認待ちを混ぜない
- 失敗を反省文で終わらせず、手順、検査、テストの直しへつなげる

公開、外部への送信、マージは自動で承認しません。自動検査が通っても、人が確かめたことにはなりません。

## 動かす

Python 3.11 以上と git が要ります。

```bash
git clone https://github.com/nexus-ai-2045/fractal-decision-ecosystem.git
cd fractal-decision-ecosystem
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m scripts.fde_workflow_check --json
```

## 読む順

1. [概念の説明](docs/fde-concept-guide.md)
2. [全体の図](SYSTEM_OVERVIEW.md)
3. [毎回見る運用カード](operating-card.md)
4. [対話の決まり](dialogue-protocol.md)
5. [判断の軸](axis-registry.md)
6. [最小の定義](core.md)

## 主なプログラム

| ファイル | 役割 |
|---|---|
| [fde_workflow.yaml](fde_workflow.yaml) | 作業の流れの定義。`scripts/fde_workflow_check.py` が確かめる |
| `scripts/fde_target_workflow.py` | 決めた検査を動かし、人の確認の手前で止まる |
| `scripts/fde_feedback_packet.py` | 実行結果から学びの記録を作る。[形式の説明](docs/feedback-loop-packet.md) |
| `scripts/fde_task_manager.py` | 仕事の順番を決める。[説明](TASK_MANAGER.md) |
| `scripts/fde_route_failure_check.py` | [失敗の型の名前](docs/route-failures.md)を文書と照らす |
| `scripts/post_merge_cleanup.py` | マージ後のブランチを片付ける。[説明](docs/post-merge-cleanup.md) |

文書には、作った時の環境にしかない道具や役割の名前が残っています。`dependency-registry:` で始まる名前、`cmux_` で始まるスクリプト、`search_route.py`、`fde_lint.py`、`runtime-boot-branching.md`、過去の決定（`decisions/`）に出てくるファイルには、ここに入れていない物があります。`trusted-targets.json` と `examples/target_workflow.json` は架空の対象を使った例で、そのままでは動きません。

## 利用条件

オープンソースではありません。読んで確かめ、手元で検査を動かす範囲を想定しています。[LICENSE](LICENSE) と [権利について](RIGHTS_NOTICE.md) を読んでください。安全上の連絡は [SECURITY.md](SECURITY.md) にあります。
