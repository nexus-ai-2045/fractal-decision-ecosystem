---
name: route-smoke
description: 新しい外部の経路や新しい用途を、初めて使う前に試す時
related: [external-routes, test-levels]
---

# 新しい経路は先に小さく試す

設計の議論を長く続けず、先に smoke を切ります。

- 新しい経路も、新しい用途（HTML、レビュー、実時間、まとめ処理）も、本番の前に 1 packet で試す。
- 小さい同じ入力を、複数の経路に投げて比べる。
- 本体は、結果の場所と点だけを見る。

```text
input: 20-80 行の markdown packet
ask: 1 問だけ
expected: 20 行以内 or 1 artifact
return: local output path
main read: <= 20 lines
```

```text
route_smoke:
- route:
- file_upload: yes/no
- file_download: yes/no
- elapsed:
- cost_or_quota:
- token_eff: 1-5
- time_eff: 1-5
- impl_eff: 1-5
- parallel_eff: 1-5
- freshness: 1-5
- output_quality: 1-5
- recovery_path:
- next_best_use:
```
