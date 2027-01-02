---
name: pr-body-check
description: PR の題名と本文に個人情報が無いか調べる時（pr_body_hygiene_check）
related: [commands, pr-review-signal]
---

# PR の本文の検査

squash merge をすると、PR の本文がそのまま commit に残ります。手元の pre-push hook はこの commit に効かないので、マージの前に調べます。

- GitHub Actions での使い方は [pr-hygiene.yml](../../.github/workflows/pr-hygiene.yml) にあります。
- 題名と本文は、`run:` に直接書かず環境変数で渡します。直接書くと、本文に書かれた命令が実行されます。
- 本文は後から直せるので、`edited` でも動かします。
- 見つけた値は `***` に置き換えて出します。
- 自分の名前などを足す時は、`PR_HYGIENE_DENYLIST` にカンマ区切りで渡します。
- release の PR では、README を見直した印（`readme_review`、`readme_change`、`readme_reason`）も求めます。
