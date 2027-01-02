---
name: search-order
description: 何から順に探すか、どの種類の情報源を使うか決める時
related: [capability-order, thin-source, search-stop]
---

# 探す順番

1. `local first`: リポジトリ、手元のメモ、担当の状態、決定を先に見る
2. `official first`: 技術、API、仕様は公式の文書と一次情報を優先する
3. `existing implementation`: 既にある script、共有の部品、パッケージ、OSS の実装を探す
4. `external comparison`: 足りない時だけ web、流行、コミュニティを見る
5. `cross-check`: 大事な判断は 2〜3 の出典で照らす

1 回の検索で使う出典は、この中から[最大 3 本](search-stop.md)です。新しい仕組みを作る前の順番は[別](capability-order.md)です。

| 出典の種類 | 例 | 主な使い道 |
|---|---|---|
| `library-search` | 手元のメモと文書、リポジトリの grep | 既にある知識 |
| `official-docs` | OpenAI、Anthropic、Google、GitHub の文書 | 仕様、公式の機能 |
| `trend` | GitHub trending、X、ニュース、コミュニティ | 旬、市場の変化 |
| `OSS` | リポジトリ、issue、PR、release | 実装例、採用の候補 |
| `web` | 一般の web、ブログ、記事 | 補助 |
| `YouTube-video` | YouTube、NotebookLM、文字起こし | 暗黙知、教育、発信の素材 |
| `internal-log` | 開発の記録、受け箱、報告 | 自分たちの事実の履歴 |

流行は取り込んでも、すぐ事実にはしません。候補にし、手元の smoke を通します。
