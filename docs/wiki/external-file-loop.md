---
name: external-file-loop
description: 外部 AI に長い読解、比較、反証を頼む時の基本の流れを知りたい時
related: [before-sending, external-routes, review-request, wait-budget]
---

# 外部 AI とはファイルでやり取りする

本体の文脈を汚さずに、外部 AI の長文読解、反証、比較、HTML の作成を使うための流れです。深い読解や比較は、会話の本文ではなくファイルで渡し、戻りもファイルに保存します。本体は、場所と短い採否だけを読みます。

```text
手元の packet -> 外部 AI へアップロード -> 結果のファイルを保存 -> 本体は 40 行以内だけ読む
```

```text
external_ai_file_loop:
- input_packet_path:
- target_route:
- upload_method:
- payload_container_type:
- sent_files:
- remaining_files:
- needed_files:
- question:
- expected_artifact:
- output_save_path:
- main_read_limit: 40 lines
- type1_risk: none / yes
- integration_action:
```

- 背景、材料、問い、出力の形を 1 ファイルにまとめる。生の記録を全部渡さず、話題ごとに組み合わせる。
- 参照、一覧、正本を相手が読めない時は、展開した一覧か別名のファイルを付け、packet に元の参照と展開したファイルの両方を書く。
- 返答は、報告か受け箱に保存する。
- 本体への報告は「場所と 3 行の要約」まで。

複数のファイルの渡し方は[添付の形](attachments.md)にあります。
