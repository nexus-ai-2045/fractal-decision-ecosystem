---
name: minimal-packet
description: 作業を始める時に、最低限書く項目を知りたい時
related: [work-mode, eight-axes, packet-fields-goal]
---

# 最小の packet

```text
packet_id:
intent:
mode:           # search | implement | review | operate | ideate | decide
who:
what:
why:
when:
where:          # 作業場所と保存先を併記してよい
how:
howmuch:
withwhat:       # 根拠 / [事実|推測|不明] / search_depth: L1|L2|L3
closure_rule:   # mode ごとの完了の条件
```

- 短い作業は `who / what / why / when / where` だけで足りる。`how / howmuch / withwhat` は、実装、調査、公開の判断、外部 AI との連携など、危険や迷いがある時に足す。
- `mode` と `closure_rule` は、始める時に必ず書く。
- 小さな作業では、判定の過程を毎回は見せない（`over_triage_visible`）。

## 詳しい packet が要る時

委任、外部への送信、採否の判断では、項目を足します。正本は次の 3 ページです: [目標と範囲](packet-fields-goal.md)、[分担と予算](packet-fields-team.md)、[送信と証拠](packet-fields-delivery.md)。

必須の項目が欠けた packet は `packet-invalid` とし、[例外](exceptions.md)の `unknown-or-conflict` へ落とします。これを `user-stop` とは呼びません。`user-stop` は、人間がはっきり止めた時だけです。不明は推測で埋めず `[不明]` と書きます。
