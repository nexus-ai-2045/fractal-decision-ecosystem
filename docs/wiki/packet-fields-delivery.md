---
name: packet-fields-delivery
description: 詳しい packet の、送信・到達・証拠・失敗の項目と値を確かめる時
related: [before-sending, delivery-receipt, send-failure, fact-labels]
---

# packet の項目: 送信と証拠

| 項目 | 意味と値 |
|---|---|
| `pre_send_decision` | [送る前の判断](before-sending.md): `send_now / capture_first / ask_missing_context / hold / reroute` |
| `route_authority` | 経路の正本。実行前に読む一覧、手順、wrapper を並べる |
| `payload_fingerprint` | 渡す本文やファイルの同一性。最低でも `path / byte_size / checksum_or_first_last_line / prompt_language` |
| `fact_label` | 主張の[事実の札](fact-labels.md)。確認済みと未確認を混ぜない |
| `user_signal` | `[ユーザー指摘]`。`fact_label` と分ける |
| `delivery_receipt` | [届いた証拠](delivery-receipt.md) |
| `external_review_state` | `not_sent / sent / received / failed / held / invalid_surface / timeout / not_applicable` |
| `send_status` | `ok / failed / held / unknown / not_applicable` |
| `failure_kind` | `none / attachment_failed / wrong_surface / timeout / payload_too_large / secret_risk / selector_drift / unknown` |
| `postmortem_action` | `none / retry_with_new_route / reroute / human_gate / add_check / archive_with_reason` |

外部 AI、ブラウザ、端末、API、担当へ渡す時は、上の項目を省きません。判断の決まりは、リンク先のページにあります。
