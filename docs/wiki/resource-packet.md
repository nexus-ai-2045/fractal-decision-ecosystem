---
name: resource-packet
description: 残りの資源を記録する項目と、確認した証拠の扱いを知りたい時
related: [resource-check]
---

# 資源の確認の記録

```text
resource_budget_gate:
- target_runtime:
- checked_at:
- reset_at:
- days_until_reset:
- daily_weekly_budget:
- conversation_turns_since_check:
- dispatches_since_check:
- heavy_tool_runs_since_check:
- resource_cost_attribution:
  - suspected_driver:
  - evidence_log:
  - mitigation:
- context_left:
- context_used:
- five_hour_left:
- weekly_left:
- active_tasks:
- status_evidence: terminal_read | screenshot | user_paste | unknown
- spark_candidate: yes | no
- routing_decision: keep_local | spark_delegate | delegate | collect_only | hold | move_to_fresh_runtime
```

状態を出すコマンドは、端末の読み取り、画面の写し、貼られた出力のどれかで、実行されたことを確かめます。入力欄に残っているだけなら未実行です。
