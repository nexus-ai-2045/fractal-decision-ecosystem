---
name: waiting-contract
description: 返事待ち、保留に入る時。待ちを残して作業を終える時
related: [wait-budget, human-approval, delivery-receipt]
---

# 待ちの約束

`held` や待ちに入る時は、何を待つのかを消しません。同じ packet、やること、担当の状態のどれかに残します。

```text
waiting_contract:
- waiting_for:
- expected_reply:
- check_owner:
- next_check_at:
- wake_trigger:
- timeout_or_cooldown:
- fallback_action:
- return_to:
```

無いまま待つのは `waiting_contract_missing` です。完了、採用、閉じる判断に使いません。
