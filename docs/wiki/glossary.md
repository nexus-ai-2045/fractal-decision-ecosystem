---
name: glossary
description: この Wiki で使う言葉（本体、担当、Type1、正本など）や、略称の書き方が分からない時
related: [layer-words, roles]
---

# 言葉の意味

| 言葉 | 意味 | 原文や記録での名前 |
|---|---|---|
| 人間 | 最終判断をする人。ユーザー本人 | CEO、user、human |
| 本体 | 依頼を受け、採否と統合を持つ AI | Codex 本体、Codex-main、technical judge / integrator |
| 担当 | 責任の区切り | lane、owner |
| 委任先 | 本体から作業を受ける物 | delegate、worker、subagent、sidecar |
| 正本 | 唯一の情報源 | SSOT |
| packet | 判断や連絡に要る項目だけの短い記録 | packet |
| 確認の関所 | 満たすまで先へ進まない確認 | gate |
| Type1 | 戻せない、または外に影響する操作。[一覧](human-approval.md) | Type1 |
| 戻り先 | 横道や委任の後に戻る本線 | `return_to`、`return_path` |
| 利用者側の正本 | このリポジトリに無い、使う人の環境にある物 | operator-local adapter |
| 画面 | ブラウザや端末の送り先 | surface |
| 受領書 | 送達や実行の証拠の記録 | receipt |
| 吸収 | 要点をこの Wiki に取り込むこと | absorb |

## 書き方

- 人が読む文では、最初に「Fractal Decision Ecosystem（FDE）」と書き、後は FDE と書きます。専門の略語だけで終えず、必要なら日本語の説明を付けます。
- 本文、見出し、説明は日本語。コードの名前、schema の項目、ファイル名、GitHub Actions の語、前付けのキーは英語のままにします。
- 日付は、来歴、ライフサイクル、証拠、報告、監査のために使います。概念、見出し、経路、確認、閉じ方の名前には入れません。
