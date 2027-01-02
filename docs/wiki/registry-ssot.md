---
name: registry-ssot
description: 正本の管理、置き場所の規則、検査や札に関わる key の意味を調べる時
related: [registry-rules]
---

# key: 正本、規則、検査

| key | 能力 |
|---|---|
| `typology-placement` | ファイルの種類と置き場の全体の正本 |
| `typology-lifecycle` | ライフサイクルの全体の正本 |
| `ssot-registry` | 話題と、正本のファイルの対応表 |
| `ssot-loader` | 対応表を通して読むことを強制する層 |
| `ssot-lint` | 対応表の整合とずれの検査 |
| `ssot-git-change-review` | 正本、FDE、一覧の変更を commit の前に見直す手順 |
| `placement-rules` | 責務の境界と、正本かどうかの判定の基準 |
| `structural-separation` | 抽象の層を分ける原則 |
| `ssot-split` | 全体と手元の正本を分ける流れ |
| `ssot-obsidian-alias` | メモの別名で見つけやすくする（任意） |
| `voice-guard` | 音声入力のあいまいさの確認 |
| `ai-ratchet-gate` | 主張と出典の、形のある汎用の検証（agent.fact_output） |
| `fact-provenance` | 毎回の事実の来歴（区切りの印、封筒、hash の結び付け）の hook と、ずれの検査 |

## FDE に取り込み済み（`absorbed`）

| key | 能力 | 今の場所 |
|---|---|---|
| `fact-gate` | 事実の札と不明の扱い | [事実の札](fact-labels.md) |
| `entry-guided-fact-label` | 札の確認の証拠 | [主張の確認](claim-check.md) |
| `scope-gate` | 範囲、Type1、振り替え | [例外](exceptions.md) |
| `security-baseline` | 安全の基準 | `SECURITY.md`、[安全契約](../../ai-contact-safety-contract.md) |
| `official-capability` | 新しい仕組みの前に公式の機能と例を確認 | [作る前の順番](capability-order.md) |
| `layer-vocabulary-synthesis` | 層の語彙のまとめ | [語の区別](layer-words.md) |
| `ceo-response-gate` | 人間への応答の確認 | [対話の規則](dialogue-rules.md) |
| `content-decisions` | 発信の原則、本人の一言 | [本人の声](original-voice.md) |
| `fde-contradiction-audit-report` | 矛盾の監査の報告 | [採用の実践](practices-adopted.md) |
