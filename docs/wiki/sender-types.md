---
name: sender-types
description: 届いた質問やレビュー依頼が、誰から来た物か見分ける時
related: [recipient-types, adopt-external-review]
---

# 送り手を見分ける

経路、`message_file`、画面、アプリ、作者、`reply_to` の証拠で `sender_type` を決めます。

| 証拠 | `sender_type` | 扱い |
|---|---|---|
| `route: <担当> -> top`、`message_file`、`reply_to` のある端末の packet | `internal_lane` | packet の確認と返信の約束を優先 |
| subagent の id、worker の結果、変えたファイル、試験 | `internal_agent` | 差分と試験の記録を優先 |
| ブラウザの画面、提供元の名前、外部 AI の生の返答 | `external_ai` | 札、別のレビュー、手元の確認を必須 |
| ユーザーの会話、人間の判断、明示のレビュー | `human` | 短い確認と判断を優先 |
| 証拠が衝突か不足 | `unknown` | `sender_type_unknown` として保留。最大 1 問で聞くか、根拠の場所を変えて確かめる |

`unknown` のまま、相手の形を勝手に外部 AI、人間、担当に寄せません。`review_target_type` と `sender_type` の両方が決まってから、採否、実装、返信へ進みます。
