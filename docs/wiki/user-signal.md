---
name: user-signal
description: ユーザーの指摘や違和感を、外部レビューや事実とどう比べて扱うか決める時
related: [fact-labels, repeated-correction, gate-order]
---

# ユーザーの指摘の重み

ユーザーが「おかしい」「こうして」「前に言った」「それは違う」と、運用の判断や目的をはっきり直した時は、`confidence: high` を付けます。

- 外部 AI のレビュー、一般論、実行環境の推測より優先する。手元の事実と矛盾しない限り、外部の「任意」や「推測」より上に置く。
- ただし、ファイルの中身、実行の結果、外部サービスの状態など、見れば真偽が決まる物は、手元の確認を優先する。
- 採否では `[ユーザー指摘]` と `[事実: source]` を分けて示し、混ぜない。

```yaml
human_judgment_signal:
  label: "[ユーザー指摘]"
  source: user / top-dialogue / lane-reply
  confidence: high / medium / low
  statement:
  applies_to:
  conflict_policy: user_signal_over_external_review_unless_local_fact_contradicts
  verification_needed: yes / no
```

## 違和感を捨てない（R6）

「なんか違う」「気持ち悪い」「ちょっと待って」は信号です。軸、状態、次の動きに落とします。標準は `axis: meaning, state: ambiguous, next_move: up` です。
