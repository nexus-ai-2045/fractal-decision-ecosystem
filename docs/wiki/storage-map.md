---
name: storage-map
description: 情報、決定、報告、手順をどこに保存するか決める時
related: [new-surface, not-in-fde, old-files]
---

# 何をどこに置くか

新しい規則、prompt、流れ、script、ファイルを作る前に、今ある置き場を探します。「利用者側」は、このリポジトリに無い環境ごとの置き場で、[一覧の key](registry-records.md) で指します。

| 種類 | 置き場 |
|---|---|
| 判断の動作、長く残る不変条件、手順 | この Wiki |
| してよい、いけない（方針） | `SECURITY.md`、[連絡の安全契約](../../ai-contact-safety-contract.md)、[事実の札](fact-labels.md) |
| 長く残る決定 | `decisions/`。担当ごとの決定は利用者側（`lane-decisions`） |
| 現在地、次の行動、待ち行列、妨げ | 利用者側（`lane-status`、`lane-queue`、`todo`）か、有効な文書 |
| 調査、監査、実測 | 利用者側（`reports`） |
| 知見（よい実践など） | [採用必須の実践](practices-adopted.md)か、利用者側（`reports`） |
| 引き継ぎ | 利用者側（`handoff-index`） |
| 判断待ち、連絡の packet | 利用者側（`inbox`）。レビューの形は[依頼文](review-request.md) |
| 個別の詳しい手順 | 利用者側（`playbooks`）か、対象のリポジトリの手順書 |
| 外の正本、正本の管理 | [外の依存の一覧](registry-rules.md) |
| 作業中の下書き | 公開の境界の外にある、非公開の作業場所 |

保存先で意味が固定されます。同じ規則を 2 か所に書きません。
