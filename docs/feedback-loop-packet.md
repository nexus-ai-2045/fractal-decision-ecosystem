# feedback packet

`fde.feedback.v1` は、実行する側から FDE へ学びを戻す最小の記録です。正本は [schema](../schemas/fde_feedback_packet.v1.schema.json) です。

```text
FDE の判断 -> 実行する側の Plan / Do / Check / Act -> fde.feedback.v1 -> 検証 -> 仕組みの更新か人の判断 -> 次の Plan
```

- FDE は、問い、範囲、担当、止まる所、学びの戻り先を決めます。
- 実行する側は、Plan / Do / Check / Act の証拠を作ります。
- 会話の全文や道具の生の出力は入れません。`check.evidence` は、種類と場所（`kind` と `ref`）だけを持ちます。

## 使い方

```bash
python scripts/fde_feedback_packet.py --input feedback.json --json
python scripts/fde_feedback_packet.py --from-receipt receipt.json --manifest manifest.json --write draft.json --json
```

`--input` は読むだけです。`--from-receipt` は、`fde_target_workflow.py` の受領書から下書きを作ります。`--write` を付けた時だけ、今いるフォルダの下に書きます。

下書きの `act.decision` は `hold` か `revise` だけで、`check.human_review` は `pending` に固定します。

## 採用の扱い

`act.decision=adopt` は、packet にそう書いてあるだけでは許可しません。コマンドは常に拒否します。採用する時は、承認した packet の SHA-256 を、プログラムから `validate_feedback_packet` へ渡します。ID だけの承認は、レビューの後に中身を差し替えられるので使いません。

## 守ること

- 失敗か改善がある時は、`act.update_targets` を `route / skill / gate / test / ssot / roadmap` から選びます。
- 成功して更新が要らない時だけ、`act.failure_kind` を `none`、`act.update_targets` を `["none"]` にします。
- 128 KiB を超える入力、重複したキー、空白だけの必須項目、個人のパス、秘密らしい値は拒否します。
- 項目を変える時は、独自に足さず、新しい版を作ります。
