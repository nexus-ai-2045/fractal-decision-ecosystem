---
name: dev-process
description: 設計からマージ後の片付けまでの、開発の順番と省ける条件を知りたい時
related: [dev-card, test-levels, done-conditions]
---

# 開発の順番

```text
Design -> smoke & preflight -> blocker 前提の research & design completion -> TDD
-> human gate -> implementation & orchestration -> verification & tests
-> PR & human gate -> PR push -> merge -> post-merge verification
-> post-merge cleanup (scripts/post_merge_cleanup.py --apply)
```

- 省けるのは、危険が低く、戻せる範囲だけ。Type1、公開、外部送信、認証、秘密、本番、設定、hook、正本の変更では省かない。
- 実装では TDD を既定にし、不具合の修正は、失敗する回帰の試験から始める。
- 長く残る判断は `decisions/ADR-NNNN-short-title.md` に残す。番号は `python scripts/adr_next.py`。外部の issue ではなく、まずリポジトリの ADR に書く。
