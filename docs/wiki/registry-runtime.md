---
name: registry-runtime
description: 起動、実測、保証、PDCA、端末、ブラウザの道具に関わる key の意味を調べる時
related: [registry-rules]
---

# key: 実行、起動、道具

| key | 能力 |
|---|---|
| `runtime-boot` | 起動の入口の正本 |
| `startup-boot-gate` | session の始めに段階（tier）の約束を差し込む、警告だけの確認。正本と写しの SHA-256 のずれの検査と、飛ばす出口を持つ |
| `codex-restart` | Codex の起動と復帰の手順 |
| `measurement-gate` | 測れる主張の実測、影の観測、昇格の判断 |
| `operational-command-smoke` | コマンドの dry-run、smoke、検証、報告、回帰をつなぐ約束 |
| `runtime-guarantee-matrix` | 実行環境ごとの保証の差（hard / warn / fail-closed / fail-open） |
| `low-pdca-orchestrator` | 目標、分解、配る、確かめる、直す、を回す共有の skill |
| `cross-runtime-primitives` | 実行環境をまたぐ共通の操作の語彙 |
| `shared-scripts` | 実行の wrapper、解決の道具 |
| `shared-lib` | 共通のライブラリ |
| `cmux-reference` | 端末の多重化（cmux）の操作の参照 |
| `cmux-browser-review-send` | ブラウザの AI の画面を見つける道具 |
| `cmux-socket-cli` | 端末とブラウザの遠隔呼び出しの薄い通信 |
| `cmux-browser-js-error` | ブラウザ操作の事前確認と代わりの道 |
| `ai-case-route` | 外部 AI の経路の判定 |
| `inbox-quiet-loop` | 静かな待ちのタイマー |
| `grok-cmux-pane-route` | Grok へ pane やファイルで渡す経路 |
| `discord-context-bridge` | Discord の生の読み取りと、学びの引き継ぎだけの橋 |
| `agent-selection` | 裏の agent へ配る、結果を回収する判断の候補 |
| `codex-top-socket-channel` | Codex と上位の判断役の、socket での試用の経路（`withheld`） |
| `grok-tools` | Grok のブラウザ、http、scraper の実験（`withheld`） |
