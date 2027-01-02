---
name: pr-review-signal
description: PR の CI が緑の時に、レビュー済みと言ってよいか確かめる時
related: [pr-body-check, done-conditions, delivery-lanes]
---

# CI の成功はレビュー済みではない

3 つの層を分けます。1 だけで 2 や 3 を満たしたとは扱いません。

1. CI / check run: 実行環境と確認が通った証拠
2. 自動レビュー: bot が実際にレビューしたか、未実行や無効だったか
3. 人間のレビュー: マージや release の前の人間の判断

Cursor Bugbot が無効、コメントが説明だけ、自動レビューが未実行なら、緑でも結論は `human_review_required` です。check run は成功したのに、本文には「Bugbot 未実行、人間のレビューが必要」と書かれていた実例から作った決まりです。

PR を作った後の締めで、次を保存して実行します。

```bash
gh pr view <PR> --json reviews,comments,statusCheckRollup > pr-review.json
python scripts/pr_review_signal_check.py --pr-json pr-review.json --json
```

マージや release の前に「人間レビュー済み」と言う時だけ、`--require-human-review` を足して通します。

| 返る項目 | 意味 |
|---|---|
| `checks_success` | CI が成功しているか |
| `cursor_bugbot` | 実行されたか、無効か未実行か |
| `codex_review_signal` | Codex のレビューのコメントが見えるか |
| `automated_review_coverage` | 自動レビューを採れる信号とみてよいか |
| `human_review_required` | 人間のレビュー待ちに戻すか |
| `do_not_treat_check_success_as_review_approval` | 検査の成功を承認と読み替えてはいけないか |
