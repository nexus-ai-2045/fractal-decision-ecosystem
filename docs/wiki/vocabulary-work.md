---
name: vocabulary-work
description: 会話に出た語（MECE、packet、test、drift、shadow、route_mode など）を、どの軸で見て次に何をするか決める時
related: [vocabulary-state, vocabulary-knowledge, vocabulary-chains]
---

# 語彙: 振り分け、検証、運用

用語の辞典ではなく、語が出た時に、次に見る軸、方法、保存先をつなぐ表です。出す形は `term / pattern_family / namespace / scope / out_of_scope / abstraction_layer / primary_axis / method / next_link / target_file`。語彙を足す時は、3 枚の表（これと[状態と役](vocabulary-state.md)、[知識と設計](vocabulary-knowledge.md)）のどれかに足します。

| 群れと入口の語 | 軸 | 切り口とまとまる概念 | 応用できる隣の概念 |
|---|---|---|---|
| 振り分け: MECE、TREE、branch、first-match、reroute、park | WHY / WHEN | 条件で必ずどこかへ落とす。例外の優先、収束の点、次の動き | value chain、double diamond、3x3 |
| 約束: protocol、HTTP、packet、header、body、status、cache、trace id | HOW | 封筒と中身を分ける。intent、route、owner、evidence、return_path、closure_rule | API design、event sourcing、workflow engine |
| 検証: test、pytest、lint、smoke、unit、integration、contract、E2E、acceptance、exploratory、regression、user-layer | HOWMUCH | 検証の深さを選ぶ | QA、acceptance criteria、observability |
| 運用のずれ: monitoring、alerting、health check、drift、stale、broken link、SSOT drift、role drift、index drift | WHEN / WITHWHAT | 正本、参照、役割のずれを見る。古い参照、欠けたリンク、想定外の状態、繰り返された訂正。結果は page / ticket / log | audit |
| 影の採用: shadow test、Shadow OK、pilot、ironclad、鉄板 | HOWMUCH / WHEN | 採用の後の安定を確かめる。10 回の Shadow OK、例外の packet | beta、canary、feature flag |
| 経路: route_mode、fast_reply、balanced、parallel_deep、background_watch、quick answer、token、cost、time budget | HOWMUCH / WHEN | 速さ、確かさ、費用で選ぶ | service level、QoS、triage class |
