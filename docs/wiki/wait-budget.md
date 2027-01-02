---
name: wait-budget
description: 外部 AI の返事を待つか、本体がどこまで時間と行数を使ってよいか決める時
related: [external-file-loop, waiting-contract, route-mode]
---

# 本体は待たない

外へ投げたら、その回で長く待たず、場所と回収の方法だけを残します。

| 処理 | 本体の上限 | 代わり |
|---|---:|---|
| 経路の判定 | 30 秒 | 利用者側の判定の道具（key `ai-case-route`） |
| prompt と packet の作成 | 3 分 | 委任先へファイルで |
| ブラウザの AI の待ち | 0 秒 | 画面の側で続け、結果のファイルで回収 |
| 長い結果の読解 | 40 行 | 委任先が要約のファイルを作る |
| HTML の実装 | しない | ブラウザの AI が作り、委任先が保存し、smoke |

待つ状態に入る時は[待ちの約束](waiting-contract.md)を残します。
