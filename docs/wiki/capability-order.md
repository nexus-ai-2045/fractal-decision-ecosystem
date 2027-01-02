---
name: capability-order
description: 新しい仕組みを作る前に、公式の機能や既存の物を確かめる時
related: [prior-art, search-order, new-surface]
---

# 作る前に、既にある物を見る順番

1. 公式の機能（`official_capability`）
2. 公開されている実装（`oss_prior_art`）
3. 手元の正本（`local_ssot`）
4. 既にある wrapper や部品（`existing_wrapper_or_library`）
5. 足りない分だけを作る（`gap_only_to_implement`）

- 確かめるのは最大 3 本。既にある物で足りるなら、[外の依存の一覧](registry-rules.md)の参照にする。
- よい実践や実装の方針を確かめる時は、既存のコード、共有の wrapper、試験 → 手元の GitHub の複製 → 正本 → 公式、の順で見る。

上の番号の順は「新しい仕組みを作る前」、2 つ目の順は「よい実践や実装の方針の確認」のための物です。両方に当たる時にどちらを先にするかは、決まっていません。
