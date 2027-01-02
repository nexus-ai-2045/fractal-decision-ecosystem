---
name: registry-records
description: 担当の状態、やること、報告、決定、外部 AI の設計に関わる key の意味を調べる時
related: [registry-rules, storage-map]
---

# key: 記録と、外部 AI の設計

| key | 能力 |
|---|---|
| `lane-communication` | 担当どうしの packet の正本 |
| `lane-status` / `lane-status-protocol` | 担当の現在地 / その形式 |
| `lane-queue` | 担当の待ち行列 |
| `lane-decisions` | 担当の決定の記録 |
| `lane-operating-card` | 担当の短い運用の入口 |
| `todo` | 全体のやることの現在地 |
| `handoff-index` | 引き継ぎの索引 |
| `local-chat-closeout` | 会話や session の締めと再開の入口 |
| `event-ledger` | 追記だけの記録（dispatch / ack / done / blocked / stalled） |
| `world-absorption` | 過去の対話と決定の抽象の取り込み |
| `playbooks` / `reports` / `lessons` | 手順 / 調査と監査と実測 / 教訓 |
| `inbox` / `tmp-scratch` / `dev-log` | 連絡と判断待ち / 一時の結果 / 開発の記録 |
| `ideas` / `ideas-ledger` / `ideas-inbox` | 案の置き場 / 台帳 / 受け箱 |
| `rice-rescoring` | RICE の点の付け直し |
| `research-multi-ai-prompt` | 複数の AI に相談する prompt |
| `decisions` | 決定の記録（`repo-local`: `decisions/`） |
| `brain-chains` | 入口の手順を分ける時の予約（`planned`） |
| `brain-general` / `fdecc-review-workspace` / `lane-history-drift-audit` | FDE の外の共通の考え方 / 外部レビューの作業場所 / 担当の履歴のずれの監査（どれも `withheld`） |

## FDE に取り込み済み（`absorbed`）

| key | 今の場所 |
|---|---|
| `browser-ai-review-playbook`（ブラウザの AI の送信と回収） | [ファイルのやり取り](external-file-loop.md) |
| `multi-ai-design`、`multi-ai-unified-design`（複数の AI の設計） | [分担](orchestration-gate.md) |
| `source-routing-budget`（情報源と文脈の予算） | [薄く見る](thin-source.md) |
| `current-orchestration-premise`（今の分担の前提） | [本体に残す物](role-split.md) |
| `fde-orchestration-return-stack-report`（戻り先の積み重ねの報告） | [1 周だけ回す](execution-cycle.md) |
