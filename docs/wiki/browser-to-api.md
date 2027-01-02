---
name: browser-to-api
description: ブラウザの通信を記録して API の定義やクライアントを作る前。対象の site に使ってよいか決める時
related: [practices-adopted, human-approval]
---

# ブラウザの通信から API の定義を作る

API 連携の初動の調査を短くするための実践です。採用済みですが、使える範囲は狭く決めてあります。

認証なし、読み取りだけ、利用規約に問題の無い site に限ります。認証あり、本番、外部への書き込みは Type1 で、案件ごとに承認を取ります。CDP で通信を記録し、OpenAPI 3.1 と `client.mjs` を作り、コマンド、件数、生成物を残します。見本が 1 つだけなら確信は低いので、複数で精度を上げます。応答の本文の形は、`browse network on` を併用した時だけ取れます。
