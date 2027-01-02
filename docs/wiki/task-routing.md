---
name: task-routing
description: たまった案件から次にやる物を最大3件選ぶ時。「至急」と書かれた案件や、外部に触れるか不明な案件の行き先を決める時（fde_task_manager）
related: [commands, target-workflow, human-approval]
---

# 案件を並べる

はっきり示された事実だけで点を付け、1 回に最大 3 件を選びます。題名から重要さを推測しません。入力に無い期限、約束、他の人への影響は `unknown` のまま扱い、補いません。

点を付ける順（同じ点なら古い物が先）:

1. 期限切れ、24 時間以内、7 日以内
2. はっきりした約束、暗黙の約束
3. 待っている人、止まっているチーム
4. 安全、金銭、データ、信用への危険
5. どれにも当たらない内部の改善

行き先は、表を上から見て、最初に当たった行に決まります。

| 行き先 | 条件 |
|---|---|
| `human_review_required` | 外部への送信、公開、push、PR、マージ、課金、認証、設定の変更、壊す操作に触れる。または触れるか分からない |
| `self_resolve` | 止まっている理由がある |
| `inspect` | 対応する検査の manifest が無い |
| `target_workflow` | 上のどれでもない |

`python scripts/fde_task_manager.py tasks.json --json` で動きます。入力は `fde.manager_task.v1` の配列か `{"tasks": [...]}`。必須の項目は [schema](../../schemas/fde_manager_task.v1.schema.json) が正本、実行の例は `tests/test_task_manager.py` です。計画だけを返し、実行しません。`external_actions_performed` はいつも `false` です。

## 利用する側の条件

- 情報源の adapter、実行、状態の保存、完了の反映は、FDE の外に置く。
- `unknown` を実行できる物へ格上げしない。計画の上位 3 件だけを対象にする。
- 外部の境界を、現在の会話の承認なしに実行しない。
- 1 件の失敗を封じ込め、後の安全な案件を続ける。
- 完了を、証拠と人間のレビューに結び付ける。改ざんできない形で結べない時は止める（fail-closed）。
