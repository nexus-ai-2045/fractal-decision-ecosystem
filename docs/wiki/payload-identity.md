---
name: payload-identity
description: 渡す本文やファイルが、途中で変わったり欠けたりしていないか確かめる時
related: [before-sending, attachments, delivery-receipt]
---

# 渡す物の同一性

- `payload_pointer` と `payload_fingerprint` を置く。最低でも `path / byte_size / checksum_or_first_last_line / prompt_language`。
- 本文の大きさ、言語、同一性を確かめられなければ `send_status: held`。
- `immutable_context_key` を置く。prompt、添付、返答の要約のどれかからこの鍵が消えたら `payload_confirmed: no`。
- 参照、一覧、正本を相手が読めない時は、外部 AI 向けの別名のファイル、一覧、展開した参照を作り、元の参照と展開先の両方を `payload_fingerprint` に残す。
