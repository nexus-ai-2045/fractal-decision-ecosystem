---
name: programming-depth
description: 技術の作業を、判断、設計、変更、検証、運用反映のどの深さで、誰が持つか決める時
related: [layer-responsibility, dev-process]
---

# 技術の作業の深さ

| 深さ | 名前 | すること | 持つ人 |
|---|---|---|---|
| P0 | 技術判断 | 方針、構造、正本、範囲、危険を決める | 技術の判断役（本体） |
| P1 | 実装設計 | 触るファイル、module、試験を決める | Foundation か担当 |
| P2 | コード変更 | patch、整理、script、wrapper を書く | 実装の担当、worker |
| P3 | 検証 | 試験、build、smoke、差分、記録で確かめる | 実装者とレビュー役 |
| P4 | 運用反映 | 現在地、決定、待ち行列、release の記録に反映 | 調整役か担当 |

P0 と P4 を、同じ人が抱えすぎません。P0 は技術の判断、P4 は運用への取り込みです。
