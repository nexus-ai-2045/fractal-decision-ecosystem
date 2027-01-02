---
name: external-routes
description: どの外部 AI や委任先に、どの仕事を頼むか選ぶ時
related: [external-file-loop, route-smoke, role-split]
---

# 仕事ごとの頼み先

| 仕事 | 既定の頼み先 | 戻し方 |
|---|---|---|
| 長文の読解、戦略のレビュー、反証 | ブラウザの AI（ChatGPT / Claude / Gemini / Grok） | 結果のファイルと 20 行の要約 |
| 最新の情報、出典つきの調査 | 検索の AI、web の AI | 出典と結果のファイル |
| 大量の分類、まとめての要約、評価 | API の AI | JSONL / CSV / Markdown |
| 手元の grep、棚卸し、差分の表 | 軽い AI（Spark）/ Cloud Code | 一時の置き場か受け箱の結果の場所 |
| 最後の採否、Type1 の境界 | 本体と人間 | 短い判断の packet |

得意の目安: Grok は速い HTML と画面の草案、批評。ChatGPT は構成の整理、HTML の実装、仕上げ。Claude は長文の設計レビュー、抜けの発見。Gemini は比較、Google 系の文脈、長文の整理。

## 選ぶ軸

「賢そう」ではなく効率で選びます。

| 軸 | 目的 |
|---|---|
| `token_eff` | 本体の文脈を使わない |
| `time_eff` | 待ち時間を本体が抱えず、実際の時間を短くする |
| `impl_eff` | HTML、コード、JSON、差分など、実装できる成果に直結する |
| `parallel_eff` | 同じ packet を複数へ同時に渡して比べられる |
| `freshness` | web、X、現在の情報をどれだけ新しく取れるか |

本体が直接実装するのは、どの軸でも外に出す利点が無い時だけです。
