---
name: patterns
description: orchestrator、dispatcher、harness、guardrail などの設計の型の、ここでの意味を知りたい時
related: [roles, layer-responsibility, vocabulary-work]
---

# 設計の型の意味

| 型 | ここでの意味 |
|---|---|
| `orchestrator` | 全体を分け、ほかの agent や担当を動かす。ただし全権は持たない |
| `dispatcher` | 意図を担当へ配る |
| `process manager` | 古さ、再試行、戻り先、完了を管理する |
| `harness` | session、文脈、確認、wrapper、追跡の受け皿 |
| `guardrail` | 入出力の前後の禁止線、検証 |
| `tracing` | 何が起きたかを追える証拠 |
| `eval` | 出力の質、判断材料の評価 |
| `HITL` | 人間の承認、Type1、戻せない判断 |
| `swarm worker` | 専門の担当が成果物を返す |

型に当てはめても担当が決まらない時は、`WHO`（役割）へ戻します。
