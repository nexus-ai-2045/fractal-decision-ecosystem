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

[Wiki の目次](docs/wiki/index.md)で分野を選び、分野の目次で「読む時」が合うページだけを読みます。1 ページは 1 話題で、全部を読む必要はありません。AI に使わせる時も、最初に渡すのはこの目次 1 枚で足ります。

初めて読む人は、次の順が分かりやすいです。

1. [FDE とは](docs/wiki/what-is-fde.md)
2. [1 回の判断の閉じ方](docs/wiki/inner-loop.md)
3. [作業の前の 4 つの確認](docs/wiki/four-checks.md)
4. [コマンドの一覧](docs/wiki/commands.md)

## 主なプログラム

コマンドの実行に、追加のライブラリは要りません。試験には pytest と jsonschema を使います。

| ファイル | 役割 |
|---|---|
| [fde_workflow.yaml](fde_workflow.yaml) | 作業の流れの定義。`scripts/fde_workflow_check.py` が確かめる |
| `scripts/fde_target_workflow.py` | 決めた検査を動かし、人の確認の手前で止まる |
| `scripts/fde_feedback_packet.py` | 実行結果から学びの記録を作る。[形式の説明](docs/feedback-loop-packet.md) |
| `scripts/fde_task_manager.py` | 仕事の順番を決める |
| `scripts/fde_team_plan.py`、`scripts/fde_contact_packet.py`、`scripts/fde_activity_evidence.py` | 委任の計画、AI どうしの連絡、活動の証拠を確かめる |
| `scripts/no_transport_contact_check.py` | [連絡の安全契約](ai-contact-safety-contract.md)を守り、送る仕組みが無いかを確かめる |
| `scripts/fde_route_failure_check.py` | [失敗の型の名前](docs/route-failures.md)を文書と照らす |
| `scripts/pr_body_hygiene_check.py`、`scripts/pr_review_signal_check.py` | PR の本文の個人情報を探す。検査の成功と人のレビューを分ける |
| `scripts/post_merge_cleanup.py` | マージ後のブランチを片付ける。[説明](docs/post-merge-cleanup.md) |

入力と止まる条件は[コマンドの一覧](docs/wiki/commands.md)から各ページ、記録の形は [schemas/](schemas)、入力の見本は [examples/](examples) にあります。過去の決定（[decisions/](decisions)）には、ここに入れていないファイルの名前が出てきます。今の行き先は[昔のファイル名の表](docs/wiki/old-files.md)にあります。`trusted-targets.json` と `examples/target_workflow.json` は架空の対象を使った例で、そのままでは動きません。

## 利用条件

オープンソースではありません。読んで確かめ、手元で検査を動かす範囲を想定しています。[LICENSE](LICENSE) と [権利について](RIGHTS_NOTICE.md) を読んでください。安全上の連絡は [SECURITY.md](SECURITY.md) にあります。
