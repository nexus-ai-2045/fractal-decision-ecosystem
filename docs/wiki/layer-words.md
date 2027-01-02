---
name: layer-words
description: 名前空間、範囲、レイヤー、レーン、軸、スレッド、フェーズなどの語を混ぜずに使い分ける時
related: [eight-axes, glossary, packet-fields-goal]
---

# 混ぜてはいけない語

「軸」が増えすぎた時は、次の語に分けてから packet にします。

| 語 | 意味 | 使う所 | 混ぜない物 |
|---|---|---|---|
| `namespace` | 名前空間 | 同じ語の意味が変わる境界（fde、cmux、playbook、main-top、sales、research、security など） | 担当者、抽象度、状態 |
| `scope` | 今回扱う範囲 | 読む、直す、検証する、議論する範囲 | 網羅性 |
| `out_of_scope` | 今回あえて扱わない範囲 | 全部見に行くのを止める時 | 放置、忘却 |
| `abstraction_layer` | 抽象の高さ | principle / strategy / design / operation / implementation / evidence の上下 | 担当、状態、検証の量 |
| レイヤー | 上の別名 | 会話での抽象と具体の上下 | 同上 |
| レーン | 担当 | 運営、開発、営業、コンテンツ、リサーチ、ラボなど | 抽象度、進み具合 |
| 軸 | 分類の札 | [8 つの軸](eight-axes.md)に寄せる時 | レイヤー、レーン、深度、状態の総称 |
| スレッド | 閉じる対象の話題 | `owner / next_move / done_when / exit_condition` を持つ単位 | 限りなく分かれる話題の束 |
| フェーズ | 状態、時間帯 | input、triage、active、blocked、done、archived | レイヤー、レーン |
| 深度 | 許された具体化の高さの候補の語 | 人間が決めるまでは補助だけ | レイヤーの言い換え |
| `merge_with` | 既にある話題への合流先 | 新しい話題の前の重複の確認 | 話題を増やす言い訳 |
| `exit_condition` | 終えてよい、外から見える条件 | `done_when` を観測できる形にする時 | 気分としての完了 |

話題を立てる時は `thread / namespace / scope / out_of_scope / abstraction_layer / lane / owner / next_move / done_when / exit_condition / merge_with / closure_rule` を書きます。合流先が無い時も `merge_with: none` と書き、空欄にしません。

未決（人間の判断待ち）: 「深度」を独立の語に残すか。「issue = 閉じる単位、thread = issue の束」と分けるか。
