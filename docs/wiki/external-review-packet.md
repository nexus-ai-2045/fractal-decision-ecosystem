---
name: external-review-packet
description: 外部レビューの送信から回収までを、1枚の記録に残す時
related: [before-sending, attachments, delivery-receipt]
---

# 外部レビューの記録の項目

`external_review_gate` に、次をこの順で残します。値の意味は、右のページにあります。

| 項目 | ページ |
|---|---|
| `pre_send_decision`、`pre_send_reason`、`capture_receipt`、`target_surface`、`unblock_policy`、`reroute_condition` | [送る前](before-sending.md) |
| `payload_pointer`、`payload_fingerprint`、`immutable_context_key` | [同一性](payload-identity.md) |
| `payload_container_type`、`provider_upload_capability`、`folder_upload_strategy`、`sent_files`、`rejected_files`、`remaining_files`、`needed_files` | [添付](attachments.md) |
| `external_review_state`、`delivery_receipt`、`transmit_success`（`yes / no / unknown`）、`send_status` | [届いた証拠](delivery-receipt.md) |
| `failure_reason`、`failure_kind`、`postmortem_action` | [失敗](send-failure.md) |
| `review_target_type` | [相手](recipient-types.md) |
| `sender_type`、`sender_type_evidence` | [送り手](sender-types.md) |
| `reviewer_fact_tags`、`assumption_check`、`return_to_checked_against` | [採否](adopt-external-review.md) |
