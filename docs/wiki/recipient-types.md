---
name: recipient-types
description: 依頼の相手（外部 AI、担当、内部のエージェント、人間）ごとに、渡す物と返す形を変える時
related: [sender-types, review-request]
---

# 相手ごとの約束

`review_target_type` で、渡す文脈、出力の形、採否の権限、推測の扱いを変えます。

| 相手 | 目的 | 渡す物 | 返す物 | 採否 |
|---|---|---|---|---|
| `external_ai` | 反証、発散、AI どうしの差 | 添付、参照の展開、札の要求、`immutable_context_key` | 札つきの批評 | 生では採らない。手元の確認か別の AI との差を見てから |
| `internal_lane` | 担当の境界、運用の整合 | 端末の packet、`reply_to`、`scope_route`、`closure_rule` | `blocker / fix-required / optional` とファイルの場所 | 担当の権限の中なら候補。本体が親の本線と照らす |
| `internal_agent` | 実装、局所の調査、検証 | `owner / write_scope / done_when / tests` | 差分、報告、変えたファイル、試験の記録 | 差分と試験の記録を確かめて |
| `human` | 判断、優先度、違和感 | 1 画面の要約、採否の候補、問いは最大 3 つ | 承認、却下、方向、質問 | 最上位の入力。実装の前に記録へ戻す |

外部 AI は広く使い、人間には短く判断点を絞ります。担当には約束への適合を、内部のエージェントには作業の範囲と検証の記録を重んじます。
