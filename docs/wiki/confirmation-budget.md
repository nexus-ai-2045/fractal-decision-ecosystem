---
name: confirmation-budget
description: 確認するか、推定して進むか迷った時。確信と影響から決める時
related: [ask-one-question, human-approval]
---

# 確認の予算

確信、影響、戻せるか、経路が変わるか、の 4 つで確認の数を決めます。意味、経路、ファイル、画面、コード、外部 AI のどの層でも同じです。

| 条件 | 確認 | 動き |
|---|---:|---|
| 確信が高い、影響が小さい、戻せる、経路の変化が無いか小さい | 0 | 推定して進む。必要なら `[推測]` を付ける |
| 確信が中、影響が小か中、戻せる | 0〜1 | 文脈で補えるなら進む。不明点が経路を変える時だけ 1 問 |
| 確信が低い、経路が大きく変わる | 1 | 1 問で意味を決めてから進む |
| 影響が大きい、戻せない、Type1、外部、破壊 | 1 と packet | レビューの packet と人間の承認。暗黙に推定しない |
| 決まった事、直前に明示、根拠の場所がある | 0 | 聞き直さない |

ふつうの返答では 1 問までです。

```text
confirmation_budget:
- known_context:
- ambiguity:
- confidence: high | medium | low
- impact: low | medium | high
- reversible: yes | no
- route_delta: none | small | material
- confirmation_count: 0 | 1 | 2+
- action: infer_and_execute | ask_one_question | make_packet | stop_for_type1
```
