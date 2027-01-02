---
name: target-workflow
description: 対象のリポジトリに登録した検査を自動で動かす時、動かない理由を調べる時
related: [commands, delivery-lanes, task-routing]
---

# 登録した検査だけを動かす

対象のリポジトリの検査を動かし、`review_packet` で止まります。結果は受領書として `.local/fde-target-workflow/` に残します。書くのは、終了コード、時間、出力のハッシュだけです。

動くのは、[trusted-targets.json](../../trusted-targets.json) の登録と、次がすべて一致した時だけです: origin の URL、commit、tree、引数、検査プログラムの SHA-256。変更が残っている作業ツリーでも止まります。最初の登録と `examples/target_workflow.json` は架空の対象の例なので、自分の対象に書き換えるまで何も動きません。

```bash
python scripts/fde_target_workflow.py run examples/target_workflow.json --target-repo ../demo
python scripts/fde_target_workflow.py status examples/target_workflow.json --target-repo ../demo
```

- 動かせるのは、対象の `scripts/` にある Python だけ。`-c`、`-m`、シェルは使えない。
- manifest の `capabilities` は、登録した script の意図を動かす前に確かめるための宣言。通信や書き込みを OS の側で止める物ではない。
- 最初の失敗で止まる。`--resume` を付けると、同じ manifest で通った検査を飛ばす。
- 時間を超えた検査は、子プロセスごと止める。
- 受領書は封をした証拠ではない。`status` は、受領書が今の登録と矛盾しないことだけを確かめる。
