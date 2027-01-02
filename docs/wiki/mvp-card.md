---
name: mvp-card
description: 「どの軸の MVP か」を先に切る時。製品、安全、運用、公開などの MVP を作る時
related: [dev-card, human-approval, done-conditions]
---

# MVP の軸のカード

機能の単位だけでなく、どの軸の MVP かを先に決めます。候補を 13 項目で 1 枚にしてから、実装、検証、ADR、PR へ進みます。

| 項目 | 書くこと |
|---|---|
| `mvp_axis` | product / security / ops / creative / AI dev / search / publication / rights など |
| `user_action` | 人間が実際にできるようになる 1 つの行動 |
| `minimum_value` | 何が楽になるか、何を防げるか |
| `surface` | 非公開か公開のリポジトリ、手元の自動化、外部の接続など |
| `storage_unit` | どのファイル、ADR、script、試験、PR に残すか |
| `minimum_e2e` | 最初に通す 1 本の smoke、検証、手作業の道 |
| `drift_detection` | 何が起きたら、経路のずれ、境界の漏れ、作りすぎとみなすか |
| `public_private_boundary` | 公開、外部送信、個人情報、秘密、公開範囲の停止線 |
| `rights_boundary` | 権利、特許、license、Patent Pending に触れるか |
| `done_when` | 手元の完了、運用の保証、公開できる、を分けて書く |
| `evidence` | pytest、MVP の確認、公開の準備、画面の写し、人のレビューなど |
| `adr_numbering` | 長く残る決定なら `decisions/` に ADR。番号は `python scripts/adr_next.py` |
| `next_action` | この回で実行する 1 件。大きければ分ける |

例: AI dev の軸なら「開発カード、ADR、採番、試験がつながる」。先に通すのは `adr_next.py` と pytest。

## 停止線

MVP は、公開、Patent Pending、公開範囲の変更、外部の接続への書き込みの承認ではありません。緑でも、人間のレビューが要る物は残します。
