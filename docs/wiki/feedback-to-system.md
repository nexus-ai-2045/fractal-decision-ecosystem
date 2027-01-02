---
name: feedback-to-system
description: 失敗や学びを、どこへどう戻すか、採用に何が要るかを決める時
related: [outer-loop, self-growing-loop, send-failure]
---

# 学びを仕組みに戻す

失敗や迷子を反省文で終えず、`route / skill / gate / test / ssot / roadmap` のどこを直すかを決めて実装します。

`feedback` では次をつなげます: `failure_kind`、`evidence`、`system_update_target`、`regression_test`、`promotion_decision`、`rollback_path`。直し方は `postmortem_action` に書き、根拠とつなげます。

- 自分で更新することは、自動の採用ではありません。採用には `evidence / rollback_path / adoption_gate` が要ります。
- 公開、外部への送信、認証情報、設定の変更、壊す操作は、学びの採用でも[人間の承認](human-approval.md)まで止めます。
- 実行する側から戻す記録は [fde.feedback.v1](../feedback-loop-packet.md) です。FDE は振り分けと人間の確認、実行する側は Plan / Do / Check / Act の証拠を持ちます。会話の全文ではなく、次の計画に要る最小の packet だけを渡します。
