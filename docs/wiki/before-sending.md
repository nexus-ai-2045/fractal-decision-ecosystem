---
name: before-sending
description: 外部 AI、ブラウザ、端末、担当へ送る直前。「送って」と頼まれた時
related: [payload-identity, attachments, delivery-receipt, human-approval, external-review-packet, browser-build]
---

# 送る前に決めること

「送って」と言われても、それだけを理由に送りません。外部 AI、ブラウザ、端末、API、担当のどれでも、先に `pre_send_decision` を選びます。根拠の判断なしの送信は `send_gate_missed` です。`missing / unknown` なら送りません。

| 選択 | 使う時 |
|---|---|
| `send_now` | `route_authority`、`payload_fingerprint`、`target_surface`、`return_to` が**全部確認済み**の時だけ |
| `capture_first` | 添付できるか、本文が入るか、画面が正しいかが不明。snapshot、HTML、本文、要れば画面の写しを保存し、続ける前に `capture_receipt` を残す |
| `ask_missing_context` | 足りない文脈を聞く |
| `hold` | 確かめられない |
| `reroute` | 経路が違う |

- 公開や外部への送信に当たるなら、先に[人間の承認](human-approval.md)。
- 送信と回収は `mode: operate`、`execution_mode: delegate` として閉じてから、`mode: review` の採否に入る。
- `unblock_policy`（`continue_main_line / wait_background / reroute`）を置く。外部レビューは品質の確認で、本線を止める物にしない。

## 経路の正本

記憶や直近の様子だけで実行しません。該当する物を読んでから動かします: 外部 AI の経路（key `external-ai-route`）、[ファイルのやり取り](external-file-loop.md)、ブラウザの手順（key `browser-ai-review-playbook`）、実行の wrapper（key `cmux-browser-review-send`）、今の画面の確認（`live_surface_check`。cmux なら `cmux tree --all`）。

欠けた送信、回収、保留の判定は `packet-invalid` で、`logic_bug: route-authority-missing` と記録します。**結果が成功でも**採らず、先に経路を直し、次の回で該当のページか手順を直します。
