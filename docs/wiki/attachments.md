---
name: attachments
description: 外部 AI に ZIP、複数ファイル、フォルダを添付する時。形を選ぶ時、ZIP が断られて形を変える時
related: [attachment-limits, payload-identity, before-sending]
---

# 添付の形

`payload_container_type` は `zip / single_file / multi_file / body_text / pointer_only` から、`provider_upload_capability` は次の表から選びます。実測の前は `unknown` のままにし、成功と失敗の受領書で更新します。

| 受け取れる形 | 使う物 | 失敗した時 |
|---|---|---|
| `zip_ok` | ZIP | 受領書にファイル数と checksum を残す |
| `zip_counts_inner_files` | 1 つの Markdown に畳む | ZIP は再試行しない。`file_count_limit` と記録 |
| `single_file_only` | Markdown か PDF など 1 つ | 複数の添付を避ける |
| `multi_file_ok` | 必要十分な複数のファイル | 数の上限に当たったら 1 つに畳む |
| `body_only` | prompt の本文に圧縮 | 添付なしで、本文の一致で `payload_confirmed` を見る |
| `unknown` | 小さい smoke か、前の受領書を見る | 種類を更新して別の経路へ |

## フォルダを渡す時

ZIP を既定にしません。ブラウザのファイル選択で、フォルダの中のファイルをまとめて選びます。数や大きさで断られたら、同じ `immutable_context_key` で「残りを送る」と書いて追加で送り、相手が求めた `needed_files` を優先します。足りないファイルがあれば、場所を返させます。

`folder_upload_strategy`: `file_chooser_multi_select / manifest_plus_key_files / provider_requested_files / not_applicable`
