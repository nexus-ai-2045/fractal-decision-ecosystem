---
name: inner-loop
description: 1回の判断を始めて閉じる順番（入口、packet、根拠、判断、閉じる）を知りたい時
related: [minimal-packet, closure-report, outer-loop]
---

# 内側の輪: 1 回の判断を閉じる

```text
entry -> packet -> evidence -> decision -> closure
```

| 段階 | すること |
|---|---|
| `entry` | 言葉の奥にある、本当の入口と目的を読む |
| `packet` | 問い、担当、mode、戻り先、閉じ方を短くまとめる |
| `evidence` | 事実、推測、不明、根拠の場所を分ける |
| `decision` | `adopt / park / discard / decision-needed / blocked` のどれかに決める |
| `closure` | 何が終わり、何が未保証で、次に何をするかを返す |

どこから始まっても、この型に戻れることが条件です。入口は FDE の外の前処理ではなく、FDE の一部です。戻れない物は FDE に入れず、参照、報告、案として外へ置きます。

## 手順

1. 問いを 1 行にする
2. [最初に頼まれた成果](mvp-first.md)を固定し、追加の依頼、横道、出てきた問題を横に置ける形にする
3. 危険と例外を、範囲より先に見る
4. 名前空間、範囲、抽象の高さ、担当、`done_when` を置く
5. 根拠の場所、パス、道具を変えながら、最大 3 回だけ確かめる
6. 確認済み、未確認、不明、次に確認、に分ける
7. 下の 4 点で戻る

```text
今わかったこと:
まだ不明なこと:
次にやる1手:
Done when:
```
