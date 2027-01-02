---
name: fact-labels
description: ユーザーに説明、状況の報告、判断、完了の報告を返す時。事実と推測を分ける時
related: [claim-check, user-signal, closure-report]
---

# 事実の札

ユーザーに見える説明、報告、判断、完了の報告は、札なしで返しません。

| 札 | 使う時 |
|---|---|
| `[事実: source]` | 確かめた事。出典はファイル、行、コマンドの出力、道具の結果、画面、外部の返答など、確かめ方が分かる細かさで |
| `[ユーザー指摘]` | ユーザーの指摘、補正、目的の判断。優先度は高いが、`[事実: user]` にはしない |
| `[推測]` | まだ確かめていない補い |
| `[不明]` | 出典、パス、道具を変えても閉じない事。推測で埋めない |

- 確認済みと未確認を、同じ箇条に混ぜない。
- `完了 / 送信済み / レビュー済み / 採用` は、合う根拠と札が無ければ言わない。
- 付け忘れは `fact_output_gate_missed` とし、うっかりではなく入口の穴として次の回に直す。
- 札の意味の正本はここ。主張と出典の機械的な検証は、利用者側の別の契約（key は `ai-ratchet-gate`）が持ち、無ければ保留か飛ばす。意味の定義を検証の側へ写さない。実行環境ごとの差は、key `fact-provenance` と `cross-runtime-primitives` が扱う。
- 表示の前の接続、検証した物と表示する物の一致、無効な主張を表示しない否定の smoke、の 3 つを確かめるまで、その実行環境は `not_enforced`。強制済みと言わない。実行環境ごとの保証は key `runtime-guarantee-matrix` が持つ。

```text
fact_output_gate:
- fact_label: [事実: source] | [推測] | [不明]
- user_signal: [ユーザー指摘] | none
- source_pointer:
- unknowns:
- mixed_claims_separated: yes | no
- route_failure: none | fact_output_gate_missed
```
