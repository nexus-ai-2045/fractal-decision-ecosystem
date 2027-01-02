---
name: commands
description: このリポジトリのコマンドの一覧と、終了コードの意味を知りたい時
related: [task-routing, target-workflow, pr-body-check, cleanup-command]
---

# コマンドの一覧

`python scripts/<名前>.py` で動きます。終了コードは、通れば 0、問題があれば 1。どれも、公開、送信、push、マージをしません。手元の確かめは `python -m pytest -q` と `fde_workflow_check` です。

| コマンド | すること |
|---|---|
| `fde_workflow_check` | [fde_workflow.yaml](../../fde_workflow.yaml) が、決めた流れと停止点から変わっていないかを見る |
| `fde_route_failure_check` | 失敗の名前が、schema と[文書](../route-failures.md)で一致しているかを見る |
| `fde_task_manager <入力> [--limit 1-3]` | [案件を並べ、行き先を決める](task-routing.md) |
| `fde_target_workflow run\|status <manifest>` | [登録した検査を動かす](target-workflow.md) |
| `fde_feedback_packet` | 学びの記録を検証する、下書きを作る（[契約](../feedback-loop-packet.md)） |
| `fde_team_plan --input <入力>` | 委任の計画、または分けない理由を検証する |
| `fde_contact_packet --input <入力>` | [AI どうしの連絡の計画を検証する](contact-packet.md) |
| `no_transport_contact_check` | 連絡の契約がそろい、送る仕組みが混ざっていないかを見る |
| `fde_activity_evidence --input <入力>` | [活動の証拠を検証する](activity-evidence.md) |
| `pr_body_hygiene_check` | [PR の題名と本文から個人情報を探す](pr-body-check.md) |
| `pr_review_signal_check --pr-json <入力>` | [検査の成功と人のレビューを分ける](pr-review-signal.md) |
| `post_merge_cleanup [--apply]` | [マージ済みの枝を片付ける](cleanup-command.md) |
| `adr_next` | 次の判断記録（ADR）のファイル名を出す |
