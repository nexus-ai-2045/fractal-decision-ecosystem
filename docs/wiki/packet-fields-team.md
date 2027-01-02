---
name: packet-fields-team
description: 詳しい packet の、分担・経路・予算の項目を書く時。分けない理由を書く時
related: [orchestration-gate, route-mode, packet-fields-goal]
---

# packet の項目: 分担と予算

| 項目 | 意味と値 |
|---|---|
| `execution_mode` | この回の動き: `summarize / delegate / execute / review / decide / park` |
| `orchestration_required` | 分担が要るか: `yes / no` |
| `orchestration_reason` | その理由 |
| `delegate_plan` | 読む、変換、送信、回収、レビューの分担 |
| `codex_main_role` | 本体に残す役: 採否、最小の編集、統合、ユーザーへの説明だけが基本 |
| `route_mode` | 速さ、確かさ、費用の選択: `fast_reply / balanced / parallel_deep / background_watch` |
| `budget` | token、時間、費用、危険の上限。例: `token: low`、`time: 10m`、`cost: no paid API`、`risk: no external write` |
| `force_level` | 渡す時の急ぎ方。`WHEN_FREE` 空いたら、`QUEUE_NEXT` 次に、`FORCE_NOW` 今の作業を中断。書かなければ `WHEN_FREE` と見るが、渡す時は明示する |
| `confirmation_budget` | [確認の数](confirmation-budget.md)の上限: `0 / 1 / packet` |

## 決まり

- `orchestration_required`、`route_mode`、`budget` を空にしない。`budget` は 4 つのうち少なくとも 1 つを書く。
- 広い読み取り、複数の対象、外部 AI、送信、回収、比較レビューは `yes` が既定。
- `no` には理由が必須。無ければ `packet-invalid`。
- `yes` には `delegate_plan`、`codex_main_role`、`return_to` が必須。これらか `precheck`、`route_mode`、`budget` が `missing / unknown` なら採用を止め、経路の修復と分担の作成へ戻る。
- `execution_mode` が `delegate / review / park` なら `return_to` を置く。戻り先の無い委任を作らない。
- `delegate / review / decide` なら `precheck` を置き、`return_to` が今の状態と矛盾しないか見る。
