---
name: cleanup-command
description: マージの後に、いらない枝や作業ツリーの記録を片付ける時（post_merge_cleanup）
related: [commands, dev-process]
---

# マージの後の片付けのコマンド

```bash
python scripts/post_merge_cleanup.py --json --cwd ../your-repository
python scripts/post_merge_cleanup.py --apply --json --cwd ../your-repository
```

`--apply` を付けなければ調べるだけです。付けると、origin を取得し、統合済みの手元の枝を消し、消えた作業ツリーの記録を片付けます。

- `main`、`master`、release-please の枝は消さない。
- 今いる枝と、ほかの作業ツリーが使っている枝は、消さずに報告する。作業ツリーそのものも消さない。
- squash merge は、GitHub に枝、commit、統合先を問い合わせ、3 つとも合う時だけ統合済みと見る。`gh` が無い時は「証拠なし」とし、消さない。
- 調べられなかった時は、正常と報告せずに誤りで終わる。

手順は[マージ後の片付け](../post-merge-cleanup.md)、理由は [ADR-0006](../../decisions/ADR-0006-post-merge-cleanup-closeout.md) にあります。
