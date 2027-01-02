---
name: test-kinds
description: 試験の種類ごとに、何を見て何を証拠に残すか確かめる時
related: [test-levels]
---

# 試験の種類と証拠

| 種類 | 見るもの | 証拠 |
|---|---|---|
| `unit` | 関数や小部品が正しいか | 試験名、合格の記録 |
| `property-based` | 想定外の入力や組み合わせで不変の条件が崩れないか | 条件の定義、反例を小さくした記録 |
| `integration` | module、wrapper、DB、待ち行列がつながるか | 試験か dry-run |
| `contract` | 渡す側と受ける側の packet や schema の約束が合うか | JSON Schema、Pact、両側の検証 |
| `snapshot` | ひな形、出力、packet が黙って変わっていないか（golden master も） | 基準との差分、承認済みの ID |
| `smoke` | 主な動線が壊れていないか | 最短の本番に近い実行 |
| `e2e` | ユーザーの目で端から端まで動くか | ブラウザ、CLI、流れの証拠 |
| `user-layer` | 実際の人が迷わず使えるか | 画面の写し、出力、操作の時間 |
| `regression` | 既知の不具合が戻っていないか | 固定の入力、専用の試験 |
| `blocker` | 落ちると先へ進めないか | 止まった理由、担当 |

`property-based / contract / snapshot` は試行中の語彙です（ADR-0140、提案中）。運用の標準に上がるまでは、価値の高い script だけに使います。
