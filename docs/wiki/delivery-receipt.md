---
name: delivery-receipt
description: 送った物が本当に届いたか、「送信済み」「レビュー済み」と言ってよいか確かめる時
related: [send-failure, waiting-contract, adopt-external-review]
---

# 届いた証拠

送ったつもりで閉じません。

```text
delivery_receipt:
- surface_confirmed:
- payload_confirmed:
- attachment_or_body_confirmed:
- response_or_null:
- collected_at:
```

**`send_status: ok` は、次が全部そろった時だけです。**

1. 送り先の画面が正しい
2. 渡す物が、本文か添付として届いた
3. `payload_fingerprint` と画面の投入内容が一致した（この時だけ `transmit_success: yes`）
4. 回答、または明示の null が回収された

1 つでも欠けたら `failed / held / unknown` です。採用の判断へ進まず、経路の修復、保留、戻り先へ戻します。送る意図があるのに届いた確認を省くのは `send_path_unconfirmed` です。

## レビューの状態

`not_sent -> sent -> received`、または `failed / held / invalid_surface / timeout` へ、はっきり移します。

- レビューの証拠に入れてよいのは、`external_review_state: received` **かつ** `send_status: ok` だけ。
- それ以外は妨げか保留の証拠（held evidence）として保存し、本線へ戻す。`adopt / revise / reject` へ直接進めない。
- 未送信、添付の失敗、profile lock、selector drift、timeout は `held` か `failed`。レビュー済みにしない。
