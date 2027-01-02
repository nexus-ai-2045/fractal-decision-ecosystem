---
name: sales-content-check
description: 提案、納品、返信、投稿など、営業やコンテンツの外に出る物を扱う時
related: [human-approval, original-voice]
---

# 営業とコンテンツを外へ出す前の確認

送信、提案、納品、公開、返信の成果物は、実行の前に次を確かめます: `type1_status`、`approval_ref`、`external_action`、`gate_evaluated_at`。

- 利用者側に Type1 の検査がある時は使う。問題が出たら、送信、納品、公開へ進まない。
- 検査が無い環境では、[連絡の安全契約](../../ai-contact-safety-contract.md)に従い、人間の承認まで止める。
- これは運用での確認です。hook での強制は別の作業です。担当のフォルダの場所は前提にしません。

```text
sales_content_type1_audit:
- authority: ai-contact-safety-contract.md | operator-local Type1 lint
- result: pass | issues | not_applicable
- action: proceed | hold_for_type1_gate | ask_human
```
