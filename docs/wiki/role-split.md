---
name: role-split
description: 本体に残す仕事と、委任先へ逃がす仕事を分ける時
related: [orchestration-gate, delegation-rules, layer-responsibility]
---

# 本体に残す物、逃がす物

| 本体に残す | 逃がす |
|---|---|
| 問いの切り方 | 広い読み取り |
| 採用、棄却、保留 | 複数の画面の操作 |
| 最小の編集 | 外部 AI への送信と回収 |
| 差分、試験、smoke の最終確認 | 画面の部品や wrapper のずれの調査 |
| ユーザーへの報告 | 比較表の作成 |

最終の判断、公開の承認、認証、マージ、外部への送信は任せません。受け取るのは、根拠、差分、問題点です。役割、戻す物、採否を決める人、止める人を先に決めます（[ADR-0004](../../decisions/ADR-0004-team-formation-orchestration-gate.md)）。

## 名前の層を混ぜない

| 層 | 名前 | 役割 |
|---|---|---|
| 公式の機能 | Subagent / Explore / Plan / Hook / Status line / Permission / Worktree isolation | Claude Code に元からある部品 |
| 手元の役割 | researcher / planner / implementer / reviewer / router / log_keeper / diff_taker | 運用での役 |
| FDE | namespace / scope / abstraction_layer / evidence / closure_rule | 問いを閉じる packet |

公式の概念を手元の名前で上書きせず、手元の役を公式の機能のように言いません。本体は委任の管理だけの役ではなく、実装の判断、差分の統合、検証、正本への反映を最後に受け持ち、実装を配ることと軽いずれの修復も担います。
