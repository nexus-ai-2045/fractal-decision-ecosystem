---
name: main-thread
description: 毎回の作業の最初に、本線と戻り先を決める時。横道や委任から戻る時
related: [session-start, mvp-first, packet-fields-goal]
---

# 本線と戻り先

```text
本線:
今閉じる1件:
mode:
execution_mode:
戻り先(return_to):
main_line_age:
precheck:
route_authority:
payload_fingerprint:
immutable_context_key:
fact_label:
```

- 本線が空なら作業しない。横道に入る時も `return_to` を置く。
- `main_line_age`（本線を最後に現在地と照らしてからの経過）が古い、または不明なら、採用、外部への送信、長い作業の前に、今のやることや担当の状態と照らし直す。
- `immutable_context_key` は、外部 AI や委任先が要約しても消してはいけない復帰の鍵。既定は `correlation_id + return_to + payload_fingerprint`。

## 戻り先の確かめ方

`return_to` は文字の一致だけで閉じません。外部 AI、ブラウザ、端末、担当へ渡した結果を採用、棄却、保留にする前に、今のやること、担当の状態と照らし、`precheck` か `delivery_receipt` に残します。保管済みの案件を本線にしません。

```text
main_thread_check:
- return_to:
- active_todo_pointer:
- lane_status_pointer:
- archive_conflict_checked: yes | no
- result: matched | mismatched | unknown
```

`mismatched` か `unknown` なら採用へ進まず、`held` にして本線の確認へ戻ります。

## 読む量

全文を読み直しません。本線と根拠の場所だけで動き、要る時だけ 1 ファイルか 1 節へ降ります。`source_check` は検索の語ではなく、`done`、`na`、公開の解決先で閉じます。
