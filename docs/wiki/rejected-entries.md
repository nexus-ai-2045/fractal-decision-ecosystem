---
name: rejected-entries
description: 候補を却下、破棄する時。却下した案の再浮上を防ぐ時、もう一度採りたい時
related: [lifecycle-mini, shadow-ok]
---

# 却下した候補を再浮上させない

| 項目 | すること |
|---|---|
| `decision` | 決定の記録（`decisions/` か利用者側）に、Source、Rationale、Impact、再開の条件を書く |
| `memory` | 起動時の記憶や参照がある時だけ、却下への参照を足す |
| `propagate` | 現在地、計画、正本の一覧、写しなど、再浮上の元を rejected にそろえる |
| `detector` | 最終の候補を出す前に、正本の一覧の状態の列を、変わらない ID（1 行に 1 状態）で確かめる |
| `repair` | 再浮上したら、上の 4 つを同じ session で埋め直す |

- 決定の記録や項目名の検索は、人が読む補助だけ。否定の文に誤って当たるので、判定の根拠にしない。
- 再び採るには、人間がはっきり再開を示すことと、Type1 のレビューの packet（[人間の承認](human-approval.md)）が必須。
- 試すのは 1 担当から。[Shadow OK](shadow-ok.md) 10 回の後に、全体への展開を検討する。例外 1 件で数え直す。
