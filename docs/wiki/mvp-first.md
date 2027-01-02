---
name: mvp-first
description: 作業中に追加の依頼や別の問題が出て、本線を続けるか迷う時
related: [main-thread, enough-not-too-much]
---

# 最初に頼まれた成果を先に閉じる

- `first_requested_mvp` を 1 行で固定する。空にしない。
- 追加の依頼、途中の問題、改善案は、成果の `done_when` に直結しない限り `side_requests` へ横に置く。本線を奪わせない。横に置くのは放置ではなく、担当、`return_to`、再浮上の条件を持つ保留か振り替え。この 3 つを持てない物は、今は捨てる。
- 途中の問題は、成果の `done_when` に直結する妨げか、後で直せる改善かを分ける。全部は解かない。

| `problem_scope` | 使う時 |
|---|---|
| `must_fix_for_mvp` | 成果の完了に必要 |
| `hold` / `reroute` | 不要。改善案、周りの最適化、別の経路の修理 |
| `ignore` | 扱わない |

- `must_fix_for_mvp` でない問題で、ブラウザ、端末、画面の部品、共有の wrapper を深く調べない。
- 完了の報告は、成果の本体、横に置いた物、妨げを分けて書く。
