---
name: practices-adopted
description: AI の開発環境（CLAUDE.md、hook、設定、TDD）で、採用必須とした実践を知りたい時
related: [practices-candidates, browser-to-api, fde-filter]
---

# 採用必須の実践

`CLAUDE.md` は、プロジェクトの指示ファイル（key は `project-claude`）のことです。

| 実践 | 出典 | 当たる原則 |
|---|---|---|
| `CLAUDE.md` は短く具体的に。重い手順は規則か skill へ | Claude Code の公式文書 | ビュー分離、文脈の節約 |
| 検証できる成功の条件を先に置く | 同上 | 検証、出自追跡 |
| Explore → Plan → Implement → Commit | 同上 | ライフサイクル、直列化 |
| hook は、例外を 1 つも許さない強制に使う | 同上 | 構造的不可能 |
| hook での拒否は `exit 2` か JSON の decision を正しく使う | 同上 | 構造的不可能 |
| hook は、安全な環境で十分に試してから本番へ | 同上 | 検証、ライフサイクル |
| `settings.json` の managed / project / local と優先順位を区別する | 同上 | 正本のずれの防止 |
| 実装では TDD の skill を既定にする | 手元の skill、Fowler / Beck | 検証、少しずつ変える |
| 不具合の修正は、失敗する回帰の試験から | 手元の skill | 検知、検証 |
| `CLAUDE.md`、規則、文書、hook を自分で編集するのは Type1 に当たる。人間の承認なしに変えない | 手元の不変条件 | 人間最終判断 |
| hook のつながりを `CONTROL-PLANE.md` と `settings.json` で照らす。実体の正本は `settings.json` | 手元の hook | 直列化、構造的不可能 |
| 設定、hook、skill の変更は、差分、stage したパス、戻し方を残す | 過去の事故 | 出自追跡 |
| [ブラウザの通信から API の定義を作る](browser-to-api.md) | 手元の試作 | 出自追跡、ライフサイクル |

反映先は、`CLAUDE.md` と実装の段、hook の計画と段階の確認、設定と hook の一覧、コミットの前の確認。browser-to-api は手順書（key `playbooks`）です。

TDD、後戻りの防止、完了前の検証、コード以外の成果物の検証は、いつも有効な規則です。
