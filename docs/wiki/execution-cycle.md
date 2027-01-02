---
name: execution-cycle
description: 仮説、違和感、広い調査、開発の対話、外部レビューを走らせる前に、1周の進め方を決める時
related: [main-thread, enough-not-too-much]
---

# 1 周だけ回して戻る

思いつきで走らせません。毎回の実行の前に、今の FDE と照らしてから 1 周だけ回し、親の本線を確かめます。

| 段階 | すること |
|---|---|
| `plan` | `question / done_when / exit_condition` を 1 行にする。無しに委任、ブラウザ、端末、外部 AI、担当との対話へ進まない |
| `route_design` | `route_mode / delegate_plan / route_authority / budget` を選ぶ。token、時間、費用、危険の上限を持つ |
| `run_once` | 最小の packet、smoke、worker で 1 回だけ走らせる |
| `return_check` | `return_to` を、今のやること、担当の状態、親の本線と照らす。2 周目の前に必ず行う |
| `absorb_or_repair` | `adopt / hold / reject / reroute` を記録する |

- `return_check` が `mismatched / unknown` なら採用へ進まず、親の本線を更新する。
- 親の本線が `missing / changed / stale` なら、`repair_plan` を 1 行で作り、固定し直してから再開する。
- この 1 周を忘れたら `execution_assurance_missing`。文書ではなく、確認、lint、wrapper のどれかを直す。
