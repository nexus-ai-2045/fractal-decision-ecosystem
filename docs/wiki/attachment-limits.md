---
name: attachment-limits
description: 添付がファイル数や大きさの上限で断られた時、全部を渡しきれない時
related: [attachments, send-failure]
---

# 添付の上限に当たった時

`file_count_limit` と `payload_too_large` は、すぐ失敗にしません。最初の `sent_files / rejected_files / remaining_files` を保存し、追加の送信で閉じられるなら `progressive_disclosure` へ進みます。1 つに畳むだけに決めず、次から選びます。

| 進め方 | 使う時 | 終わる条件 |
|---|---|---|
| `progressive_disclosure` | 全部は渡せないが、足りない物を相手に選ばせられる | 最小の束で問い、`needed_files / unneeded_files / next_chunk_request` を回収 |
| `single_file_rollup` | 構造より全体の読解が大事 | 出典の見出しつきの 1 つの Markdown に畳み、checksum を残す |
| `chunked_followup` | 相手が追加の領域を指定した | `chunk_id / included_files / prior_context_key` を付けて追加で送る |
| `ask_for_missing_context` | 相手が「分からない」と返した | 足りない理由を `needed_files` として回収し、送り直すかを決める |

- `progressive_disclosure` の依頼では、最初に「足りないファイルがあれば `needed_files`、無ければ `enough_context: yes`」を出させる。
- 追加で送る時は `immutable_context_key` と `prior_context_key` を保つ。
- ZIP の拒否、ZIP の中の数の上限、添付の画面の失敗は別の失敗です。失敗の記録は[送信の失敗](send-failure.md)、ZIP の中の数で断られた時の形は[添付の形](attachments.md)にあります。
