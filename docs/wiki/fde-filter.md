---
name: fde-filter
description: 外部のよい実践、流行、公式文書、外部 AI の提案を採用するか決める時
related: [six-principles, practice-diffusion, practices-adopted]
---

# 外の案を採る前の 6 つの問い

外のよい実践、GitHub の流行、手元の複製、公式の文書、外部 AI のレビューは、直接採りません。

```text
input -> 6 原則 -> adopt-required / candidate / hold / reject
```

| 問い | 原則 |
|---|---|
| 状態、正本、commit の更新が 1 つの経路に寄るか | 直列化 |
| 文ではなく、hook、検査、権限で防げるか | 構造的不可能 |
| proposed、testing、adopted、rejected、archive があるか | ライフサイクル |
| 人間向けの報告と、元のデータが混ざっていないか | ビュー分離 |
| 出典、差分、記録、`generated_by`、時刻が残るか | 出自追跡 |
| 意味の変更を、人間が承認する形か | 人間最終判断 |

- 結果は、採用必須、採用候補、保留、捨てる、に分ける。
- 設定、規則、hook、skill に入れるのは採用必須だけ。候補は一覧か報告に留め、動いている環境へ直接入れない。
- hook や検査の類は、手元の不変条件の試験が先。外の流行は後。
