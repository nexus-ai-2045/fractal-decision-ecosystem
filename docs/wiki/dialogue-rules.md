---
name: dialogue-rules
description: AI と人間が話す時の規則 R1〜R11 の全体と、適用する範囲を知りたい時
related: [dialogue-mistakes, ask-one-question, dialogue-packet]
---

# 人間との対話の規則

ある担当だけの規則ではなく、コンテンツ、調査、コード、判断のすべてに効きます。

| 番号 | 規則 | ページ |
|---|---|---|
| R1 | 問いは 1 問に圧縮する | [聞き方](ask-one-question.md) |
| R2 | 抽象と具体の往復は 3 回まで | [掘り下げの上限](three-by-three.md) |
| R3 | 採用は点で決める | [点で決める](scoring.md) |
| R4 | 発信の文は AI の作文から始めない | [本人の声](original-voice.md) |
| R5 | Type1 は人間の承認まで止める | [承認](human-approval.md) |
| R6 | 違和感を捨てない | [ユーザーの指摘](user-signal.md) |
| R7 | 事実、推測、不明を分ける | [事実の札](fact-labels.md) |
| R8 | 音声の誤変換を疑う | [あいまいな語](ambiguous-terms.md) |
| R9 | session またぎは参照で再開 | [session の始め](session-start.md) |
| R10 | 確認の数を予算で決める | [確認の予算](confirmation-budget.md) |
| R11 | 極端な過補正に気づく | [過補正](overcorrection.md) |

- 範囲の外: 担当どうしの連絡の packet、端末の操作、裏で動く AI への委任と回収、担当ごとの運用の制約、hook や設定での強制。これらは別の正本が持つ。
- 調査、コード、判断の 4 つの AI のレビューは、最初に R1、R3、R7、R10、R11 を通す。
- 更新するのは、新しい失敗の型を見つけた時（1 文、見つけ方、直し方を足す）、人間の指示で規則が増減した時、語彙に新しい項目が入り整合の確認が要る時、R4 の元の決まりが変わった時。
