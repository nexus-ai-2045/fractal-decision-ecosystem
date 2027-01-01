# FDE 全体図

この overview は、FDE の完成図を1枚で確認するための入口です。
FDE は product runtime ではなく、AI作業を目標から運用保証、学習、system updateまで閉じる判断・開発制御面です。

```mermaid
flowchart TD
    Goal["goal / boundary"]
    Inventory["official / OSS / local SSOT inventory"]
    Entry["entry"]
    Packet["packet"]
    Evidence["evidence"]
    Decision["decision"]
    Closure["closure"]
    Verify["lint / unit / integration<br/>smoke / E2E / regression"]
    Guarantee["operational guarantee"]
    Feedback["feedback / failure classification"]
    Update["route / skill / gate / test<br/>SSOT / roadmap update"]

    Control["判断制御面<br/>operating-card / dialogue-protocol / axis-registry"]
    LocalOps["ローカル運用面<br/>pytest / fde_workflow_check"]
    PublicBoundary["公開境界面<br/>human review"]
    Adapter["隣接product adapter<br/>device app / avatar / transport"]

    Goal --> Inventory --> Entry --> Packet --> Evidence --> Decision --> Closure
    Closure --> Verify --> Guarantee --> Feedback --> Update --> Goal
    Control --> Entry
    Closure --> LocalOps
    Closure --> PublicBoundary
    Control -. 吸収しない .- Adapter
```

## 判断制御面

FDE は、曖昧な依頼を毎回 `entry -> packet -> evidence -> decision -> closure` に戻します。
ここで見るものは、主に `README.md` と `fde_workflow.yaml` です。

`entry -> packet -> evidence -> decision -> closure` は内側の判断loopです。外側では `goal_and_boundary -> capability_inventory -> roadmap -> preflight -> implement -> verify -> operational_guarantee -> feedback -> system_update` を回し、学習結果を次のgoalへ戻します。

## 2本のdelivery lane

```mermaid
flowchart LR
    Intake["owner / scope / goal / boundary / return path"]
    Feedback["Decision Experience<br/>question / axis / evidence / closure"]
    Delivery["Autonomous Execution<br/>TDD / verify / receipt / review packet"]
    Human["Human review<br/>push / PR / merge / release / cleanup"]
    Next["next Plan"]

    Intake --> Delivery
    Delivery --> Feedback
    Feedback --> Next
    Delivery --> Human
    Human -->|approved result| Feedback
    Human -->|not approved| Delivery
```

Decision Experienceは問い・根拠・採否を所有し、Autonomous Executionは実装・検証・closeoutを所有します。portableな契約はこのrepo、workspace固有の採用は運用正本側が所有し、`fde.feedback.v1`で接続します。target workflow の `intake.return_path` はこの packet schema を指し、`schema_bound` は接続契約の固定を意味します（runtime emit / auto-adopt ではない）。人間承認が必要な外部境界は自走範囲に含めず、review packetで止めます。

## 継続学習面

feedback は失敗を記録して終わりません。`failure_kind` と `postmortem_action` を evidence に接続し、`route / skill / gate / test / ssot / roadmap` のどこを直すか決めます。system update の採用には `evidence / rollback_path / adoption_gate` が必要です。

## 公開境界面

public release、repository visibility 変更、external send、patent filing は、現在の会話で対象と操作を明示した人間承認があるまで止めます。
local gate success は public release approval ではありません。

## 隣接product adapter

device app、avatar、transport は、FDE 本体へ吸収しない隣接 product です。
FDE は判断制御面としてこれらの製品仕様や実装を抱え込まず、必要な時は adapter 経由で接続するだけにとどめます。
device/app/OS/avatar/transport の仕様検討は、この repository ではなく別 product 側で行います。
