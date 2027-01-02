---
name: delegation-rules
description: 委任の指示を書く時、並列の数を決める時、委任先の完了を確かめる時
related: [role-split, resource-check, execution-cycle]
---

# 委任の決まり

増やせばよいわけではありません。渡す前に、範囲、成果物、smoke を切ります。

- 渡す前に 1 回、`phase / step / expected_output / smoke` を置く。
- 1 つの委任は、原則 1 ファイルか 1 つの概念。複数の成果物を詰めない。
- 指示に、返す物の条件（smoke の結果、妨げ、変えたファイル）を入れる。
- `cp`、`mv`、小さな一括の置き換え、小さなファイルの読みは、本体で行い渡さない。
- 並列は通常 2 件まで。3 件以上は、探索の時か、対象が独立していて戻り先がはっきりしている時だけ。
- 完了は会話の記録だけで決めない。対象のファイルの更新時刻、差分、smoke を見る。

```text
delegation_efficiency:
- phase:
- step:
- delegate_scope: one_file | one_concept | exploratory
- expected_output:
- smoke_required:
- max_parallel:
- return_to:
```
