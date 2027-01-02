---
name: packet-fields-goal
description: 詳しい packet の、目標・範囲・戻り先・閉じ方の項目を書く時
related: [packet-fields-team, packet-fields-delivery, layer-words]
---

# packet の項目: 目標と範囲

| 項目 | 意味と決まり |
|---|---|
| `question` | 問いを 1 行で |
| `mode` | `search / implement / review / operate / ideate / decide` |
| `namespace` | 正本の群れ、概念の空間。担当（`lane`）と混ぜない |
| `scope` / `out_of_scope` | 扱う範囲と、あえて扱わない範囲。後者で Type1、秘密、本番、破壊、外部送信を隠さない |
| `abstraction_layer` | 抽象の高さ: principle、strategy、design、operation、implementation、evidence。別名 `layer` |
| `lane` / `owner` | 担当の領域と持ち主 |
| `axis` | 分類の札 |
| `risk` | 危険と例外。`scope` より先に見る |
| `evidence` | 根拠 |
| `done_when` | 人が見て閉じたと分かる条件 |
| `exit_condition` | 次に何が起きたら終えてよいか |
| `merge_with` | 合流できる既存の話題。無ければ `none` |
| `return_to` | 委任、検索、横道の後に戻る本線 |
| `precheck` | 始める前の短い確認。例: やることと本線が合う、`return_to` がある、分担を決めた |
| `first_requested_mvp`、`side_requests`、`problem_scope` | [最初の成果と横に置く物](mvp-first.md) |
| `main_line_age` | 本線を最後に照らしてからの経過 |
| `next_move` | `stay / up / down / reroute / park / exception`（[動かし方](moves.md)） |
| `mode_result`、`closure_rule` | [成果と閉じ方](work-mode.md)。混ぜない |

`namespace / scope / out_of_scope / abstraction_layer / owner / risk / evidence / done_when / exit_condition / closure_rule` は空で進めません。話題を増やす前に `merge_with` を確かめます。
