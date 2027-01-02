---
name: self-growing-loop
description: 繰り返し起きる問題を、FDE の規則として取り込むか決める時
related: [update-rule, feedback-to-system, fde-filter, shadow-ok]
---

# FDE を育てる流れ

育てますが、本文は膨らませません。

```text
observe -> packetize -> score -> pilot -> verify -> human_gate_if_needed
  -> absorb_or_quarantine_or_discard
```

| 段階 | 決まり |
|---|---|
| `observe` | ずれ、妨げ、繰り返された訂正を拾う |
| `packetize` | 最小の packet にする |
| `score` | [点で決める](scoring.md) |
| `pilot` | 影の試行、1 担当、1 コマンド、1 規則で試す |
| `verify` | 差分、記録、試験、レビューで確かめる。失敗したら 1 回だけ直し、また失敗したら隔離か破棄 |
| `human_gate_if_needed` | Type1、外部、振り分けの根本、意味の変更は、人間の承認まで止める |
| `absorb` | 本文は短く、詳細は参照か一覧へ |
| `quarantine` | 採用の後に害が出た規則を一時隔離し、`rejected / archived / repair` に分ける |

同じ packet で `pilot -> verify -> repair` を 2 周以上回しません。2 周目で閉じない物は `3x3-exhausted` か `decision-needed` に戻します。

## 取り込む条件

- 同じ型の問題が 2 回以上起きた
- 出典、見つけ方、直し方がある
- 本文に入れると、毎回の判断が明らかに良くなる
- 試験、smoke、ブラウザの AI のレビューのうち、目的に合う根拠が 1 つ以上ある
- 1 行で書けない時は、参照に逃がす

この輪は、会話、検索、実装、hook、起動、外部 AI、経営判断のどの層でも回します。内の声と外の監査（外部 AI、web、OSS、実運用の記録、ユーザーの違和感）を受け続け、採否の判断は内側で閉じます。外の案は、手元の文脈に訳して（`localize`）から `pilot` に入れます。
