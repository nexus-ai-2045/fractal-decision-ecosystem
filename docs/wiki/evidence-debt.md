---
name: evidence-debt
description: 相手（外部 AI、担当）の返答に推測や不明が残り、追加で何を渡すか、同じ論点を何周まで往復するか決める時
related: [adopt-external-review, handoff-pdca]
---

# 相手の推測と不明を、渡す証拠に変える

連絡やレビューの依頼は、答えさせるだけでなく、次にこちらが渡すべき証拠を見つけるために使います。

1. 相手に `[事実] / [推測] / [不明]` を分けさせる。
2. `[推測]` は `assumption_debt`、`[不明]` は `context_debt` として集める。
3. それを、こちらの `needed_evidence / needed_files / needed_runtime_check` に変える。
4. 追加で渡す時は `prior_context_key` と `immutable_context_key` を保ち、続きだと分かるようにする。
5. 渡せない時は、推測を採らず `hold / needs_cross_review / human_decision` に分ける。

**同じ `topic_key` の往復は最大 3 周。** 残っていても同じ相手に聞き続けず、`hold / needs_cross_review / human_decision / local_runtime_check` のどれかへ切り替えます。`topic_key` は論点の短い名前で、提供元や画面の番号ではありません。

この変換を省いて推測のレビューを採るのは `evidence_loop_skipped` です。

```text
communication_evidence_loop:
- received_fact_tags: complete | partial | missing
- assumption_debt:
- context_debt:
- needed_evidence:
- needed_files:
- needed_runtime_check:
- topic_key:
- topic_round: 1 | 2 | 3
- max_rounds_per_topic: 3
- prior_context_key:
- next_send_payload:
- close_when: all_needed_evidence_sent | max_rounds_reached | debt_marked_hold | human_decision
```
