---
name: registry-claude
description: Claude Code の規則、設定、hook、skill、記憶に関わる key の意味を調べる時
related: [registry-rules, practices-adopted]
---

# key: Claude Code の環境

| key | 能力 |
|---|---|
| `claude-rules` | 規則の正本 |
| `claude-settings` | 権限、手元の設定 |
| `claude-hooks` | hook の実体と制御面 |
| `claude-control-plane` | hook の制御面。設計、入出力、保管（archive）の状態をまとめた文書 |
| `claude-skills` | skill |
| `project-claude` | プロジェクトの入口（`CLAUDE.md`） |
| `project-docs` | プロジェクトの文書の入口（`missing-local`） |
| `memory-md` | 昔からの、または実行環境の記憶の入口 |
| `memory-cache` | 起動時に読む記憶 |
| `claude-meta-rules` | 規則の作り方 |
| `claude-invariants` | 不変条件 |
| `claude-testing-rule` | 試験の規則 |
| `claude-tdd-skill` | TDD の skill |
| `claude-api-key-skill` | API キーの寿命を管理する skill |
| `claude-optimization-guide` | 最適化の案内 |
| `claude-code-reference` | 公式の参照の要約 |
