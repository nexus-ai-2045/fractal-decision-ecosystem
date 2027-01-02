---
name: closure-report
description: 作業を閉じる時、完了を報告する形を知りたい時
related: [done-conditions, fact-labels, delivery-receipt]
---

# 閉じる時の形

```text
confirmed:
unknown:
changed:
test_or_smoke:
delivery_receipt:
external_review_state:
transmit_success:
send_status:
mode_result:
held:
next_collect:
```

- `mode_result` は成果、`closure_rule` は閉じ方。レビューの `adopt / revise / reject / unknown` は `mode_result` に書く。
- 外部へ送った時は、[届いた証拠](delivery-receipt.md)がそろわない限り、レビュー済み、採用済みとして閉じない。
- 値の一覧は[送信と証拠の項目](packet-fields-delivery.md)にあります。
