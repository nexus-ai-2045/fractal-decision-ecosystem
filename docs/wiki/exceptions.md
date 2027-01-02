---
name: exceptions
description: 停止の指示、Type1、不明や矛盾、緊急、衝突、予算切れが出た時
related: [routing-tree, human-approval, three-by-three]
---

# 例外の優先順位

左ほど強く、`user-stop` はほかの例外や振り分けで上書きしません。

```text
user-stop > type1-or-external > unknown-or-conflict > emergency-repair
  > collision-risk > 3x3-exhausted > freeze-or-budget > normal tree
```

| 例外 | 条件 | 動き |
|---|---|---|
| `user-stop` | 人間が、止めて、保留、今やらない、と言った | 自走を止める |
| `type1-or-external` | 外部送信、公開、削除、課金、認証、本番、main への push、全体の原則の変更 | 人間の承認まで止める |
| `unknown-or-conflict` | 出典、範囲、担当、安全、正本が不明 | 事実の確認か、範囲の振り分けへ。外部に触れるか分からない案件は、[人間の確認へ回す](task-routing.md) |
| `emergency-repair` | 主な成果、安全、データを守れない | 最小の修復だけ |
| `collision-risk` | 同じファイル、DB、待ち行列、担当を複数の主体が触る | 持ち主を 1 つに絞る |
| `3x3-exhausted` | 3 視点 x 3 レイヤーで解けない | 範囲、層、担当、作業場所のどれを切り直すか 1 問にし、人間へ上げる |
| `freeze-or-budget` | token、週の枠、維持モード、期限が危ない | 参照 1 行で保留 |
