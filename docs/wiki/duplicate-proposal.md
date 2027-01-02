---
name: duplicate-proposal
description: 規則の採用や Type1 の提案を出す前に、もう採用済みでないか確かめる時
related: [external-sources, new-surface]
---

# 採用済みの提案を、もう一度出さない

提案の前に、同じ中身が FDE の正本にあるかを確かめます。人間の判断を無駄に増やさないためです。

- 提案の状態名、定義、運用の決まりを、正本の該当の所と表で照らす。
- 全項目が一致したら、元の提案を `status: done`、`close-type: already-adopted` で閉じる。
- 一部だけ足りなければ、足りない分だけを `unabsorbed_candidate` として出し直す。
- 画面で見た議論は補助の証拠。正本にするのは、ファイルに残る確認、報告、FDE の本文で行う。

```text
absorbed_duplicate_proposal_gate:
- proposal:
- fde_target:
- matched_items:
- missing_items:
- closure: already-adopted | unabsorbed_candidate | needs_review
```
