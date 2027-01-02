---
name: lifecycle-mini
description: 担当の運用カードに、取り込みから保管までの決まりを書く時。観測を昇格させる時
related: [lifecycle-states, rejected-entries, storage-map]
---

# ライフサイクルの最小の型

```text
capture: どこに入るか
clarify: いつ見直すか
promote: 何になったら昇格するか
close: 何をもって閉じるか
archive: どこへ退避するか
reflect: いつ棚卸しするか
```

担当のカードには詳細を書かず、`pattern`（このページへの参照）、`capture`、`close`、`archive`、`reflect` だけを書きます。例を担当ごとに増やしません。

| 変化 | 扱い |
|---|---|
| 1 回の観測 | 報告、受け箱 |
| 2 回以上の再発 | 教訓 |
| 実行の手順になった | 手順書 |
| 全部の担当に効く | brain（共通の考え方） |
| 自動で回る | pipeline、script の設定 |

- 担当の運用カードは 80 行以内を目安にする。
- 現在地の記録には「いま、次、妨げ」だけを置き、例や歴史を積まない。
- 詳しい規約が要る時だけ、key `typology-lifecycle` を読む。
