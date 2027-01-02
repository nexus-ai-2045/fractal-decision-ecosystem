---
name: browser-build
description: HTML、dashboard、図を、ブラウザの AI に作らせる時
related: [external-routes, external-file-loop]
---

# 画面の作成はブラウザの AI に任せる

コードの生成まで任せてかまいません。

| 役 | すること |
|---|---|
| 本体 | 設計の制約と、入力の packet の場所を作る |
| ブラウザの AI | HTML / CSS / Mermaid の構成案かコードを作る |
| worker | コードを手元に保存し、リンク、表示、smoke を確かめ、本体へ場所と画面の写し（または smoke の結果）だけを返す |

本体は、必要なら画面の写しや見出しだけを見ます。
