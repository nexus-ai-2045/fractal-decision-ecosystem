---
name: prior-art
description: ブラウザ、端末、API、共有の wrapper、OSS に触る前に、正本と既存の実装を確かめる時
related: [capability-order, new-surface, registry-rules]
---

# 正本と既存の物を先に見る

検索の作法ではなく、作り直しを止めるための実行前の確認です。対象は、ブラウザ、端末、API、担当、共有の wrapper、外部 AI、OSS、GitHub、実行環境の機能です。

- `ssot_first_check` を置く。正本の管理は利用者側の key `ssot-registry / ssot-loader / ssot-lint / placement-rules / structural-separation / ssot-split` を優先し、置き場所は `typology-placement` と `placement-rules` で決める。
- 実行するなら `route_authority` を読む。ブラウザの AI は[外部 AI の手順](external-file-loop.md)、端末は key `cmux-reference`、新しい物は[既にある物の順番](capability-order.md)。
- 既存の wrapper や部品があれば、先に `--help`、dry-run、smoke を見る。足りない要素だけを変える。
- 正本が無い時は[場所が分からない時](unknown-location.md)へ。最大 3 回で見つからなければ `[不明]` とし、正本の欠落を直す対象にする。
- 「車輪の再発明」「SSOT ないの?」と言われたら、新しい実装を止め、`ssot_first_missed` として、戻す、振り替える、最小の修正、のどれかを選ぶ。一覧への未登録や置き場所の矛盾も同じ。

```text
ssot_prior_art_first_gate:
- operation:
- ssot_pointer:
- ssot_registry_key: ssot-registry | ssot-lint | structural-separation | placement-rules
- placement_key: typology-placement | placement-rules
- route_authority:
- local_prior_art:
- official_capability:
- existing_wrapper_or_lib:
- gap_only_to_implement:
- user_reinvention_signal: yes | no
- route_failure: none | ssot_first_missed | prior_art_missed
```
