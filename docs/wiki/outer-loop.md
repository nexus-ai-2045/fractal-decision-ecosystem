---
name: outer-loop
description: 目標から実装、検証、学びまでの流れ全体と、正本がどこかを知りたい時
related: [inner-loop, capability-order, feedback-to-system, test-levels]
---

# 外側の輪: 目標から仕組みの更新まで

機械が読む正本は [fde_workflow.yaml](../../fde_workflow.yaml) です。

```text
goal_and_boundary -> capability_inventory -> roadmap -> preflight -> implement
  -> verify -> operational_guarantee -> feedback -> system_update -> goal_and_boundary
```

目的は、作業を「思いついた順」から「根拠を確かめ、判断し、検証し、次の仕組みに戻す順」へそろえることです。

| 段階 | すること |
|---|---|
| `capability_inventory` | [既にある物を順に探し](capability-order.md)、足りない分だけを作る |
| `preflight` | 環境、権限、止まる所を、作業の前に確かめる |
| `verify` | `lint / unit / integration / smoke / e2e / regression` から、危険に合う物を選ぶ |
| `feedback`、`system_update` | [学びを仕組みに戻す](feedback-to-system.md) |

## 範囲

- `workflow_profile` は `repository_closeout` です。あらゆる作業の実行環境ではなく、このリポジトリの実装、検証、引き渡し、学びを閉じるための定義です。
- `external_actions_performed: false` は、その検査の実行自身が外部操作をしていないという意味です。リポジトリの過去の状態は表しません。

| 何の正本か | 場所 |
|---|---|
| 流れの定義 | `fde_workflow.yaml` |
| 毎回の運用の原則 | この Wiki |
| 測定や PDCA の詳細 | 外の正本。[外の依存の一覧](registry-runtime.md)で名前だけを指し、無ければ飛ばすか保留する。このリポジトリだけで読める |
