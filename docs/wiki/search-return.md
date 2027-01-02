---
name: search-return
description: 調べた結果を本体に返す時、受け取る時
related: [search-delegate, fact-labels]
---

# 調べた結果の返し方

長文を返しません。この形だけです。生の長文は受け取りません。

```text
confirmed:
contradicted:
unknown:
recommended_action:
sources:
```

- `unknown` を推測で埋めない。[上限](search-stop.md)まで確かめて閉じなければ `[不明]`。
- web の結果は、一次か二次か、発信元を確かめたかを書く。無ければ「二次情報、未検証」と扱う。
