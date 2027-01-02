---
name: claim-check
description: 正本のずれ、検索、hook、起動の復旧などで、1つずつの主張が正しいか確かめる時
related: [fact-labels, search-stop, three-by-three]
---

# 主張を分けて確かめる

```text
entry detect -> 3 probe -> claim split -> evidence check -> label update -> close/escalate
```

| 項目 | 決まり |
|---|---|
| 入口 | 正本のずれ、手元のメモの検索、ファイルの置き場、hook、起動の復旧、外部への壁打ちから選ぶ |
| 確かめる回数 | 入口ごとに最大 3 本。4 本目が要るなら `3x3-exhausted` へ |
| 札 | `事実 / 採用定義 / 事実寄り / 推測 / 不明 / 判断` |
| 調べる対象 | `不明`、`推測`、弱い `事実寄り`、出典が主張を直接支えない物 |
| 閉じる | 出典が主張を直接支える。または採用した定義として今の規則にある |
| 上げる | 判断、Type1、外部、3 本で閉じない不明 |

この 6 つの札は、主張を調べるこの流れで使います。ユーザーに返す時は[事実の札](fact-labels.md)を使います。
