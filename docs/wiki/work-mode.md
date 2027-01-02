---
name: work-mode
description: 作業を始める時に、作業の種類（mode）と完了の条件を選ぶ時
related: [eight-axes, minimal-packet, packet-fields-goal, closure-report]
---

# 作業の mode と閉じ方

始める時に mode を 1 つ選び、それから[軸](eight-axes.md)へ落とします。分からなければ進めず `mode_unknown` と返します。完了の条件が無い作業は始めません。

| mode | 作業 | 閉じる時に返す物 |
|---|---|---|
| `search` | 調べる、探す、既にあるか確かめる | 検索結果、妨げ、不明、候補の一覧のどれか |
| `implement` | 作る、直す | 差分、ファイルの場所、試験の結果、未解決の点 |
| `review` | 評価、反証、判断 | `adopt / revise / reject / unknown` |
| `operate` | 状態を流す、担当へ戻す、引き継ぐ | `owner / next_state / target_file / return_path` |
| `ideate` | 壁打ち、案出し、抽象化 | `idea / task / decision / lab-trial / park` のどれか |
| `decide` | 採用、保留、棄却、Type1 の判断 | `adopt / park / discard / lab-trial / decision-needed` |

## 似た項目を混ぜない

- `mode` は作業の種類。`execution_mode` はこの回の動き。あいまいなら実行せず、担当と閉じ方を決める packet に戻す。
- `mode_result` は成果（上の表の右の列）。`closure_rule` は経路の閉じ方（`done / self_resolve / escalate / reroute / continue` の受け取り条件）。「誰が、何を見て、どこへ記録したら閉じるか」を 1 行で書く。
