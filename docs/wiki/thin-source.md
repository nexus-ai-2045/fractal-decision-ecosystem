---
name: thin-source
description: 「薄く見て」と言われた時、全文を読まずに最小の情報源で済ませたい時
related: [search-order, resource-check, prior-art]
---

# 薄く見る時の情報源

| `thin_source_route` | 使う時 | 使わない時 | 証拠 |
|---|---|---|---|
| `local_stat`（grep も） | 有無、更新時刻、差分、記録の大きさ | 意味の解釈、外の知識 | コマンドの出力 |
| `source_pointer` | 正本、過去の決定、担当の約束 | 新しい外部情報、別の AI の視点 | 根拠の場所 |
| `research_pane` | 安い広い下調べ、候補出し、外の観点、長文の要約 | 手元の事実の代わり、採否、機密、Type1、未確認の実行 | 依頼と返答の記録 |
| `spark`（軽い AI） | 差分の要約、表、短い調査、試験の記録の整形 | 最終の採否、価値の判断、Type1 | 変えたファイル、試験、smoke |
| `external_ai` | 発散、反証、AI どうしの差 | 手元の情報が足りないままの採用 | 生の答えと、事実・推測・不明の分類 |
| `top_decision` | 本体が決める | | |

- 「薄く」と言われたら全文を読まず、`local_stat` → `source_pointer` → `research_pane` か `spark` の順。
- 根拠の場所は正本や公開の解決先を見るために使う。検索語を作文して証拠にしない。
- `research_pane` の答えを事実として採らない。`[推測]` か外部の返答として、手元の確認へ戻す。
- 外の CLI、API、ブラウザの AI は、先に資源、割り当て、費用、`payload_fingerprint` を確かめる。できなければ `send_status: held`。
- 選び間違えたら `thin_source_route_missed`。

```text
thin_source_routing:
- question:
- thin_source_route:
- why_this_source:
- source_budget:
- expected_output:
- adoption_gate: local_fact_check | user_judgment | top_decision | none
- route_failure: none | thin_source_route_missed
```
