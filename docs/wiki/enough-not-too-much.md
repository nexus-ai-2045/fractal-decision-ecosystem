---
name: enough-not-too-much
description: 分担、送信、返答、完了の報告の前に、やりすぎと足りなすぎを点検する時
related: [mvp-first, orchestration-gate, closure-report]
---

# 必要で十分かを確かめる

毎回の作業（turn）の前と、次の前に確かめます: 渡す、ブラウザへ送る、担当へ返す、完了を報告する。

- 分担の要否を明示する。
- `necessary_sufficient`: やりすぎと足りなすぎを分け、今回閉じる最小の単位を決める。
- `token_efficiency` と `speed_efficiency` を分けて書く。「速いが token を食う」と「token は減るが遅い」を混ぜない。
- `review_gate`: 事前のレビューが要るなら先に頼む。要らないなら理由を 1 行。
- `operational_guarantee`: 試験、smoke、受領書、状態、妨げの有無のどれで再現できるかを書く。
- 不明で止まらず、根拠の場所、パス、道具を変えて最大 3 回確かめる。閉じなければ `[不明]` として見せる。
- 忘れたら `required_sufficient_gate_missed`。うっかりではなく仕組みの穴として直す。

```text
required_sufficient_orchestration_gate:
- orchestration_required: yes | no
- route_mode:
- first_requested_mvp:
- side_requests:
- problem_scope:
- necessary_sufficient:
  - enough:
  - excess_to_avoid:
  - missing_risk:
- token_efficiency:
- speed_efficiency:
- review_gate: required | not_required
- review_target:
- operational_guarantee:
- user_shelf_down_needed: yes | no
- blocker:
- route_failure: none | required_sufficient_gate_missed
```
