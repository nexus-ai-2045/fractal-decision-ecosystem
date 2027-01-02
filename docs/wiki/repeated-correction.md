---
name: repeated-correction
description: 同じ趣旨の指摘をユーザーから2回以上受けた時
related: [user-signal, overcorrection, gate-order]
---

# 同じ指摘を 2 回受けたら

今の下の作業を続けません。上の層に戻し、意味、本線、既存の物、実行の順を整理してから、次の一手へ進みます。

例:「FDE チェックしているのか」「ブラウザを進めろ」「既存資産を生かしていない」「完了扱いではなく実際に完了しろ」「トリアージしていない」

1. `repeated_user_correction_count` を置く。
2. `route_failure` を `human_judgment_ignored`、`ssot_first_missed`、`main_thread_drift`、`semantic_triage_missing`、`evidence_loop_skipped` のどれかに分ける。
3. 返答の前に `current_lower_action` を止め、`semantic_triage` を作る。`adopt / absorb / hold / reroute / discard / blocker` に分ける。
4. 整理と吸収、分離が終わった後だけ `done` と言う。先に言って後で合わせない。

```text
repeated_user_correction_triage:
- repeated_user_correction_count:
- repeated_signal:
- route_failure:
- current_lower_action: stop | continue
- semantic_triage: adopt / absorb / hold / reroute / discard / blocker
- next_action:
```

同じ注意を 2 回受けたら、返答だけで閉じず、この Wiki、手順、依存の一覧のどれかを直します。
