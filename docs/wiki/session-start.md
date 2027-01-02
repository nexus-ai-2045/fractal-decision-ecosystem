---
name: session-start
description: 新しい session を始める時。業務の前に読む物と宣言する物を確かめる
related: [main-thread, work-mode, dialogue-rules]
---

# session の始め

業務に入る前に、次の 3 つを読みます。未読のまま進むと、mode の宣言漏れ、推測の連発、事実の札の付け忘れ、禁止の迂回が再発します。

1. [本線](main-thread.md)（毎回の最小の起動）
2. [人間との対話の規則](dialogue-rules.md)
3. [作業の mode と閉じ方](work-mode.md)と[8 つの軸](eight-axes.md)

- `fde_boot_check` を置き、読み終えたかを確かめる。未読があれば先に読む。近道をしない。
- 読んだら `mode` と `closure_rule` を宣言し、本線へ進む。
- 忘れた時は `fde_boot_unread` と記録し、mode を宣言してから再開する。重さは[確認の順番](gate-order.md)の 2 番（本線と戻り先）に準じる。
- これは宣言による運用です。「機械が保証している」と言いません。起動時の hook による強制は、別の Type1 の作業です。

```text
fde_boot_check:
- operating_card_read: yes | no
- dialogue_protocol_read: yes | no
- axis_registry_read: yes | no
- mode_declared:
- closure_rule_declared:
- route_failure: none | fde_boot_unread
```

項目の名前は元の文書名のままです。上から、本線、対話の規則、軸と mode を読んだかを表します。

session をまたぐ時は、長い記録を持ち込まず、現在地と引き継ぎの索引への参照だけで再開します（対話の規則 R9）。
