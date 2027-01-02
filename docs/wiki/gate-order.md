---
name: gate-order
description: 複数の確認が同時に要る時に、どれを先に見るか決める時
related: [exceptions, human-approval, four-checks]
---

# 確認の順番

上の行ほど優先します。衝突した時の勝ち負けを先に決めるための表です。

| 順 | 確かめること | 先に見る理由 | route_failure |
|---:|---|---|---|
| 0 | ユーザーの訂正、人間の判断 | 経路を変える最上位の信号。ただし真偽の判定ではなく、認知の罠もあり得るので根拠と分ける | `human_judgment_ignored` |
| 1 | 安全、Type1、破壊、秘密 | 取り返しがつかない、外に影響する | `safety_gate_missed` |
| 2 | 本線、`return_to`、親の本線 | 本線のずれを防ぐ | `main_thread_drift` |
| 3 | 正本、既存の物、経路の正本 | 作り直しを止める | `ssot_first_missed` |
| 4 | 残りの資源、予算、実行の状態 | token、時間、週の枠、文脈を守る | `resource_gate_missed` |
| 5 | 必要で十分な分担 | やりすぎ、足りなすぎ、抱え込みを防ぐ | `required_sufficient_gate_missed` |
| 6 | 到達、証拠、事実の札 | 送ったつもり、見たつもり、推測の混入を防ぐ | `evidence_loop_skipped` |
| 7 | 実装、smoke、commit | 正しさと保存の単位を閉じる | `verification_missing` |

- 上が未解決なら、下の結果で採用を決めない。
- 急ぐ時も 1〜3 は省かない。省くなら `not_checked` ではなく `held` か `reroute` にする。
- 「SSOT ないの?」「車輪の再発明」「違う」は 0 と 3 の両方として扱い、新しい実装を一度止める。ただし指摘も、手元の事実、安全、Type1 の根拠と照らし、認知の罠が疑われる時は短く棚卸しする。
- 順番を間違えたら反省で終えず、`route_failure` として該当の確認を補強する。
