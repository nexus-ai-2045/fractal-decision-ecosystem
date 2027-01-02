---
name: update-rule
description: この Wiki や判断の規則を書き換えてよいか確かめる時
related: [self-growing-loop, new-surface, human-approval]
---

# 規則を更新してよい時

どの更新も、出典、見つけ方、直し方、戻し方を全部持つことが条件です。

| 更新してよい | 更新しない |
|---|---|
| 振り分けの根本の意味が変わった | 単発の思いつき |
| 例外の優先順位が変わった | 特定の担当だけの手順 |
| 新しい軸が、複数の領域に効くと実証された | 長い説明、議論の記録 |
| ブラウザの AI のレビュー、手元の smoke、実運用の記録のどれかで、採用が妥当と確かめた | 出典、見つけ方、直し方のどれかが無い |

更新したら次を残します。

```text
changed:
why:
source:
diff:
verification:
rollback:
```

- 原則を足す、変える時は `Principle / Invariant / Detector / Repair Path / Evidence` に落とす（key は `claude-meta-rules`）。
- 正本、FDE、一覧の変更は、commit の前に見直す（key は `ssot-git-change-review`）。
