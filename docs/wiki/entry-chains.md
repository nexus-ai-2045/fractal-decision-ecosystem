---
name: entry-chains
description: 「作って」「レビューして」「公開していい?」などの言葉から、次の手順を選ぶ時
related: [entry-design, vocabulary-chains]
---

# 入口の言葉と決まった手順

| 入口 | 言葉 | 手順 | 主な軸 | 空振りの時 |
|---|---|---|---|---|
| 新しい案 | 思いついた、提案 | 手元のメモの検索 → 関連 → 軸 → packet | WITHWHAT | `decision-needed` |
| 答える前の事実確認 | 事実?、source?、不明 | 上と同じ検索の手順 | WITHWHAT | 不明と明示 |
| 実装 | 作って、実装、直して | packet → 範囲と危険 → TDD か smoke → 差分と試験 → FDE へ吸収 | HOW | 振り替えか上へ |
| レビュー | レビュー、評価、反論 | 4 つの AI のレビュー packet | WITHWHAT / WHY | `unknown` |
| 詰まり | blocked、stale、詰まった | [例外の優先順位](exceptions.md) | HOWMUCH | 上へ |
| session の復帰 | session-snapshot、再開 | 再起動の手順 | WHEN / WHO | 最後の状態を読む |
| 公開の判断 | 公開していい?、GO? | [コンテンツの規則](original-voice.md)と[外へ出す前の確認](sales-content-check.md) | WHAT / WHY | Type1、人間へ |

どれも安定版（v1）です。複数が当たる時は、文の中で先に出た入口を採ります。手順が 5 本を超えたら、別のページ（予約名 `brain-chains`）に分けます。
