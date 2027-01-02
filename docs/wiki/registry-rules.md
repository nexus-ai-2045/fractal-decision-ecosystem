---
name: registry-rules
description: 本文に出てくる key（cmux-reference など）の意味、使い方、無い時の扱いを知りたい時
related: [registry-ssot, registry-runtime, registry-claude, registry-records, external-sources]
---

# 外の依存の一覧: 決まり

FDE の本文には、外のファイルの場所を書きません。公開のリポジトリなので、絶対パス、個人の作業場所、端末だけのパスも書きません。代わりに、能力の名前を key として書きます。古い記録では `dependency-registry:<key>` と書かれています。

| `resolution` | 意味 | 扱い |
|---|---|---|
| `repo-local` | このリポジトリの中 | そのまま読む |
| `absorbed` | 要点を FDE に取り込み済み | 通常は外を読まない |
| `operator-local-adapter` | 利用者が自分の環境に持つ物 | 無ければ飛ばすか保留 |
| `withheld` | 非公開の資料 | 存在だけ示し、詳細は出さない |
| `planned` | 場所の予約だけ | 実体ができるまで使わない |
| `missing-local` | 参照の候補が置かれていない | 読まない。次の整理の対象 |

`mode` は `external-authority`（概念の正本が外にある）、`snapshot-imported`（取り込み済み）、`planned`、`missing-local`、`withheld` です。生の記録から取り込んだ物は `imported-source`、外部 AI の長い生の束を要約だけ扱う物は `imported-raw-cluster` と呼びます。

## 使い方

1. このリポジトリだけで閉じる作業は、`repo-local` と `absorbed` だけを使う。
2. 無い key は `not_available` として保留か飛ばす。**場所を推測して作らない。**
3. つなぐ時も、その物理の場所をここに書き戻さない。
4. 同じ能力が 2 回必要になったら、要点を FDE に取り込む候補にする。
5. 外の adapter が要る時は、表に `key / capability / resolution / mode` を足す。

表に `resolution` の注記が無い key は、`operator-local-adapter` で `external-authority` です。表は[正本と手順](registry-ssot.md)、[実行と起動](registry-runtime.md)、[Claude の設定](registry-claude.md)、[記録と外部 AI](registry-records.md)の 4 枚。FDE の中を指す昔の key は[別の表](registry-internal.md)にあります。
