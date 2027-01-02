---
name: adopt-external-review
description: 外部 AI のレビュー結果を採用してよいか決める時
related: [evidence-debt, delivery-receipt, fde-filter, user-signal]
---

# 外部レビューを採る前に

1. [届いた証拠](delivery-receipt.md)がそろっているか。`received` かつ `ok` でなければ証拠にしない。
2. 各指摘に札があるか。`reviewer_fact_tags: missing` か `assumption_check: needed` の項目は、最終の採用に入れず `provisional_adopt / hold / needs_cross_review` に分ける。
3. `[推測]` と `[不明]` を、そのまま `adopt` にしない。手元のファイル、コマンド、別のレビュー役との差で確かめる。
4. `return_to` を、今のやることと担当の状態で照らす（[本線](main-thread.md)）。
5. 残る推測と不明は、[渡す証拠に変える](evidence-debt.md)。

ユーザーの明示の判断は、手元の事実と矛盾しない限り、外部レビューより優先します。

```text
external_review_gate:（採否の部分）
- reviewer_fact_tags: required | missing
- assumption_check: done | needed | not_applicable
- return_to_checked_against: active_todo | lane_status | both
```
