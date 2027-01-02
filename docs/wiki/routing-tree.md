---
name: routing-tree
description: 依頼や論点をどの枝（回答、判断、実装、保留）へ落とすか迷った時
related: [exceptions, scoring, moves]
---

# 上から当てる振り分け

最初に当たった枝へ落とします。

1. [例外の優先順位](exceptions.md)に当たるか
2. 説明だけで閉じる → `answer-only`
3. 意味、違和感、方向が決まっていない → `strategy-meaning`
4. 情報が多すぎる → `judgment-box`
5. 担当、経路、古さが決まっていない → `coord-router`
6. 実装と検証で閉じる → `implementation`
7. 担当の成果物 → `lane`
8. 今閉じる価値がある → `score`（[点の付け方](scoring.md)）
9. 無い → `park`
