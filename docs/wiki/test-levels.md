---
name: test-levels
description: 変更に対して、lint、smoke、E2E、回帰のどこまで試すか決める時
related: [test-kinds, shadow-ok, outer-loop]
---

# 検証の段階

FDE を変えた時は、まず L0 で形式、参照、key を見て、必要に応じて上へ進みます。

| 段階 | 見るもの | 使う時 | 終わる条件 |
|---|---|---|---|
| L0 lint | 形式、参照、未定義の key、下書きの混入 | 文書、一覧、正本の変更 | 機械の検査が通る |
| L1 unit | 小さい関数、規則 | 局所の変更 | 期待する入出力が通る |
| L2 integration / contract | つなぎ目、入出力の schema、両側の約束 | ファイルの packet、wrapper、API | 境界の約束が通る |
| L3 smoke | 小さい実行で入口が動くか | wrapper、経路、FDE の規則 | 代表の正常な道が通る |
| L4 E2E | 入口から回収、比較、採用まで | ブラウザの AI、複数の画面、流れ | 入口から閉じる所まで通る |
| L5 regression | 前の失敗が戻っていないか | 不具合やずれの修復 | 既知の失敗が再発しない |
| L6 acceptance / user-layer | 期待する業務やユーザーの結果 | 完成の判定 | 人間か担当が採用を判断できる |
| 横 exploratory | 仮説が粗い時の手の探索 | 新しい経路、画面、実験 | 次の段階が決まる |

- 各検証は `done_when` か `exit_condition` を持つ。無ければ証拠ではなく作業の記録。
- 外部レビューの E2E は、束ねる、変換、送る、集める、比べる、採る、を分ける。本体が全部抱えたら失敗。

このリポジトリの検査は [CONTRIBUTING](../../CONTRIBUTING.md) にあります。
