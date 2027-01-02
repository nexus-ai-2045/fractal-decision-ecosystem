---
name: search-packet
description: 検索や調査を始める時、調べる役に頼む時に、書く項目を確かめる
related: [search-stop, search-delegate, search-return, packet-fields-goal]
---

# 検索の packet

[詳しい packet](packet-fields-goal.md) の項目のうち、次は省きません: `question`（1 行）、`mode`、`execution_mode`、`orchestration_required`、`route_mode`、`budget`、`namespace`、`scope`、`out_of_scope`、`done_when`、`exit_condition`、`return_to`、`mode_result`、`closure_rule`。検索では `mode` は `search / review / operate`、`orchestration_required` は `yes` が既定です。

検索だけの項目:

| 項目 | 書くこと |
|---|---|
| `why_search` | 探す理由。「なんとなく不安」だけなら検索しない |
| `source_order` | 見る順番。最大 3 本。例: 手元のファイル → 公式の文書 → web か外部 AI |
| `delegate_to` | 本体、Explore、Plan、researcher、外部 AI など。公式の機能の名前と手元の役割の名前を混ぜない |
| `evidence_needed` | 要る証拠 |
| `stop_after` | やめる条件 |
| `return_format` | [返す形](search-return.md) |

- 検索、広い読み取り、外部 AI の比較は、`source_order / delegate_to / stop_after / return_format` が必須。欠けたら `packet-invalid`。
- 結果、妨げ、不明、候補の一覧は `mode_result` に、閉じ方は `closure_rule` に書く。
- 外部 AI、ブラウザ、端末、API を使うなら、[送信と証拠の項目](packet-fields-delivery.md)も省かない。
