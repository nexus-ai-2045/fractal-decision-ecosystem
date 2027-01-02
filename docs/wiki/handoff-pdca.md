---
name: handoff-pdca
description: 外部 AI や別の AI に調査や反証を任せ、結果を次に生かす流れを作る時
related: [review-request, evidence-debt, self-growing-loop]
---

# 外部 AI への引き継ぎと PDCA

外部 AI は、採用を決める人ではなく、調べる、反証する、挑む役です。採否、統合、正本への反映は本体が持ちます。約束は提供元の名前に固定せず、`researcher_or_reviewer_ai -> technical_judge_or_integrator` と書きます。

```text
ai_handoff_contract:
- researcher_or_reviewer_ai:
- technical_judge_or_integrator:
- purpose:
- expected_output:
- evidence_format:
- adoption_criteria:
- return_to:
- pdca_record:
```

| 段階 | すること |
|---|---|
| Plan | 頼む前に、目的、期待する出力、採否の基準、証拠の形を決める |
| Do | AI が調査、反証、候補出し、比較表を作る |
| Check | 本体が、事実か、役立つか、採れるか、抜けが無いかを見る |
| Act | 採った物を FDE、やること、担当の状態へ反映し、採らない理由も残す |
| Improve | 次の依頼のひな形、採否の基準、役割の分け方を直す |

投げっぱなしにしません。`pdca_record` の無い引き継ぎは採用済みではなく `received_not_integrated` です。
