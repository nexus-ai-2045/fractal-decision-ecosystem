---
name: ambiguous-terms
description: 音声の誤変換、同音異義、サービス名などで、言葉の意味が 1 つに決まらない時
related: [ask-one-question, confirmation-budget]
---

# あいまいな語は、経路を決める前に意味を決める

単語だけで経路を決めません。候補を並べ、文脈で 1 つに落とします。落ちない時は黙って止まらず、1 問だけ聞きます。意味が変わる候補は「『〜』のことで合っていますか」と 1 行で確かめます（R8）。

例: 「Gemini で検索」

| 経路 | 意味 | 実行前の確認 |
|---|---|---|
| 手元の検索 | 関連するファイル、設定、履歴 | `rg`、根拠の場所 |
| web 検索 | 今の仕様、外の情報 | web が要る理由 |
| 外部 AI | prompt を投げて答えを得る | 使うことの明示、`route_authority`、`payload_fingerprint` |
| 機能の検索 | アプリの中の機能や画面 | 対象の画面、ブラウザの経路 |
| pane の検索 | 開いている pane | 端末の一覧で確認 |

```text
ambiguous_route:
- term:
- candidates:
- inferred_route:
- confidence: high | medium | low
- missing_meaning:
- clarification_question:
- action: execute | ask_one_question
```

- `confidence: low` のまま、道具、外部、ブラウザ、端末の操作へ進まない。`missing_meaning` を 1 つに絞って聞く。例:「外部 AI に投げる意味ですか、開いている pane を探す意味ですか」
- 聞けば決まるなら、妨げとは呼ばない。目的は禁止ではなく、意味を決めること。
- 音声で「ペイン」と聞こえた文脈を、Gemini や外部 AI に読み替えない。外部 AI の話か、端末の pane の話かを決め、決まらなければ 1 行で確かめ、外部のプロセスを起動しない。
