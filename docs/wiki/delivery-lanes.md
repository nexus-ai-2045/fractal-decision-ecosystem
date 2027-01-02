---
name: delivery-lanes
description: 人が決める作業と自動で進める作業の分け方、止まる所を知りたい時
related: [outer-loop, target-workflow, human-approval]
---

# 2 本の進め方

始める前に、担当、範囲、目標、境界、戻り先をそろえます。

| 進め方 | 持つ物 | 止まる所 |
|---|---|---|
| `decision_experience` | 問い、軸、根拠、採否、閉じ方 | 決まっていない |
| `autonomous_execution` | TDD、実装、検証、受領書、作業の締め（closeout） | `review_packet`（レビューに渡す記録）で必ず止まる |

- 自動の側の結果は、人が決める側へ戻し、次の計画につなげます。つなぐ記録は [fde.feedback.v1](../feedback-loop-packet.md) です。
- push、PR、マージ、release、片付けは、人間のレビューへ渡します。承認されたら結果を学びへ、されなければ実行の側へ戻します。外の境界は自走の範囲に入れません。
- 持ち運べる契約はこのリポジトリが、作業場所ごとの採用は利用する側の運用の正本が持ちます。
- target workflow の `intake.return_path` は、この packet の schema を指します。`autonomy_enforcement: schema_bound` は接続の約束が固定されているという意味で、実行時の送出や自動の採用ではありません。
