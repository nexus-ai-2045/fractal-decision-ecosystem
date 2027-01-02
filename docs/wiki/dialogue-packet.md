---
name: dialogue-packet
description: 人間に判断を求める返答を、短い決まった形にしたい時
related: [ask-one-question, fact-labels, packet-fields-goal]
---

# 人間に返す最小の packet

```text
question:        # 1 問に圧縮
decision_needed: # 何の判断が要るか（1 行）
axis:            # 主な軸
state:           # input | triage | ready | active | blocked | decision-needed | done
next_move:       # stay | up | down | reroute | park | exception
target:          # 着地先（ファイル / 担当 / 持ち主）
reason:          # 1 行
fact_label:      # [事実: source] / [推測] / [不明]
```

詳しい packet から、対話に要る項目だけを抜いた形です。
