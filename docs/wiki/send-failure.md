---
name: send-failure
description: 送信、添付、回収が失敗した時。同じ操作をやり直すか迷う時
related: [attachment-limits, delivery-receipt, feedback-to-system]
---

# 送信の失敗を分ける

`send_status` が `failed / held / unknown`、または状態が `failed / held / invalid_surface / timeout` なら、次の 3 つを置きます。種類と次の処置の無い失敗は閉じません。

| 項目 | 値 |
|---|---|
| `failure_kind` | `attachment_failed / wrong_surface / timeout / payload_too_large / secret_risk / selector_drift / unknown` |
| `failure_reason` | 具体の理由: `profile lock / selector drift / wrong surface / timeout / attachment missing / zip_not_supported / file_count_limit / attachment_dialog_failed / payload_too_large / invalid_surface` |
| `postmortem_action` | `retry_with_new_route / reroute / human_gate / add_check / archive_with_reason` |

- 上の状態でなくても、`send_status` が `ok` でない時と、`external_review_state` が `received` でない物を成果物に進める前は、必ず `failure_kind` を置く。
- 違う失敗を 1 つに畳まない。`unknown` に潰さない。
- `failure_kind: unknown` は暫定だけ。次に見る点を `add_check` か `human_gate` につなぐ。種類が不明なまま、同じ経路を再実行しない。
- `selector drift / attachment missing / file_count_limit / payload_too_large / timeout / invalid_surface` では、同じ操作を 2 回以上粘らず `reroute` か `held` にする。上限に当たった時は[続きの送り方](attachment-limits.md)を先に見る。
