---
name: moves
description: 今の層で続けるか、上げる、降ろす、振り替える、保留するかを選ぶ時
related: [routing-tree, layer-responsibility, exceptions]
---

# 次の動かし方

| 動き | 使う時 |
|---|---|
| `stay` | 同じ層で閉じられる |
| `up` | 意味、優先順位、Type1、人間の判断が要る。実行中に上の問いが変わった |
| `down` | 実装、検証、保存へ落とせる |
| `reroute` | 担当、抽象の高さ、名前空間、範囲が違う |
| `park` | 今はやらないが、再浮上の条件を残す |
| `exception` | 外部送信、秘密、本番、破壊、衝突 |

- `park` と `exception` も `closure_rule` を持つ。期限、再浮上の条件、担当の無い保留は腐るので禁止。
- どれにも落ちない時は `unknown-or-conflict` に凍結し、担当、範囲、根拠の不足だけを 1 問にして人間へ戻す。
