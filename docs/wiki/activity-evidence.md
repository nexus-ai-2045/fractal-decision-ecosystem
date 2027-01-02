---
name: activity-evidence
description: 活動の記録を、判断の根拠として受け取る時（fde.activity-evidence.v1）
related: [commands, fact-labels]
---

# 活動の証拠を受け取る約束

| 持つ側 | 持つ物 |
|---|---|
| 活動の記録 | 人、AI、道具、仕組みの元の出来事、本文、身元の来歴 |
| FDE | `event_id`、`content_hash`、担い手の分類、時刻、来歴の参照だけ |
| `fde_activity_evidence` | 読むだけの検証。取得、送信、DB への書き込み、自動の採用はしない |

- 本文、prompt、返答、URL、個人のパス、秘密は受け取らない。調べる時は `event_id` と `content_hash` から、元の側の承認済みの経路へ戻る。
- 検証に通っても、内容が本当か、本人か、同意、公開の可否、採用は保証しない。
- `identity_status=verified` は送り手の申告。検証の方法が別に確かめられるまで、事実の確かさ、認可、自動の採用を上げない。
- `content_hash` は、送り手が整えた後の重複の判定用。原文が完全であることや、匿名であることの保証ではない。
- v1 は公開の可否を運ばない。受け取った物は非公開として扱い、公開の面へ出さない。公開の可否を伝えることと元の証拠の再検証は、送り手と受け手の両方を変える後の契約で扱う。

`python scripts/fde_activity_evidence.py --input evidence.json --json` で検証します。`external_actions_performed` はいつも `false`。採否は人間のレビューで別に決めます。
