---
name: review-request
description: 外部 AI や別の AI に渡す、レビューの依頼文を書く時
related: [external-file-loop, adopt-external-review, handoff-pdca]
---

# レビューの依頼文のひな形

前付けは `title / type: inbox / status: ready-for-external / created / from / to / tags`。本文は次の順です。

1. **背景**: なぜ読ませるか。3〜5 行
2. **材料**: 場所と役割の表
3. **レビュー先の約束**
   - `review_target_type: external_ai`。反証、発散、別の AI との差、候補の抽出に使う
   - 生の答えは採用の決定ではない。本体が手元の事実と別の AI との差を確かめてから決める
   - 人間向けの要約ではないので、推測、不明、追加の確認を省かない
4. **問い**: いちばん大事な問い。必要なら追加
5. **出力の形**
6. **禁止**

## 出力の形

- 20 行以内。抜け、重複、構造の誤りを優先
- 採用 / 修正採用 / 保留 / 棄却の判定
- 各指摘に `[事実: 添付file/section] / [推測] / [不明]`。`[推測]` には事実に近づける確認を 1 行、`[不明]` には閉じられない理由（添付の不足、未確認の実行状態、外の状態など）を書く
- `[推測]` と `[不明]` を採用の根拠にしない
- `pdca_record`: `plan_assumption / do_output / check_result / act_recommendation / improve_next_prompt`
- 追加で読むべきファイルは場所だけ。添付が多すぎる、足りない、ZIP が読めない時は、推測で答えず `needed_files:` に場所だけ並べる
- OSS や GitHub の実装を勧める時は、license、再利用の許可、source か binary かを分け、未確認なら `[不明]`

## 禁止

- 秘密や認証情報を推測しない。未確認を断定しない。長文を書き戻さない
- ほかの AI との比較が要る論点を、単独のレビューで確定しない
