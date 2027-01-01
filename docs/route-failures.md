# 失敗の型の一覧

作業が決めた流れから外れた時に記録する名前です。正本は `schemas/fde_route_failure.v1.schema.json` で、ずれは `scripts/fde_route_failure_check.py` が見つけます。

| 名前 | 何が起きたか |
|---|---|
| `route_failure: none` | route failure なし。packet の既定値 |
| `route_failure: fde_boot_unread` | FDE boot gate を通らずに業務へ入った |
| `route_failure: over_triage_visible` | Lite の内部判定 (YAML / 起動宣言) をユーザーへ毎回表示した |
| `route_failure: full_trigger_missed` | Full trigger 該当作業を Lite のまま進めた |
| `route_failure: human_judgment_ignored` | ユーザーの補正・違和感・目的判断を取り込まず下層作業を続けた |
| `route_failure: safety_gate_missed` | safety / Type1 / destructive / secret の判定を飛ばした |
| `route_failure: main_thread_drift` | main thread / return_to / parent anchor から逸れたまま進めた |
| `route_failure: ssot_first_missed` | SSOT / route authority を確認せず経路選択・新規実装へ入った |
| `route_failure: prior_art_missed` | 既存資産 (prior art) を探さず再生産した |
| `route_failure: resource_gate_missed` | token / time / weekly / context の資源判定を飛ばした |
| `route_failure: required_sufficient_gate_missed` | required-sufficient (やりすぎ・足りなすぎ・抱え込み) の判定を飛ばした |
| `route_failure: evidence_loop_skipped` | delivery / evidence / fact label の確認 loop を省いた |
| `route_failure: verification_missing` | implementation / smoke / commit の検証を閉じずに完了扱いした |
| `route_failure: semantic_triage_missing` | 意味・本線・既存資産・実行順の triage を経ずに次の 1 手へ進んだ |
| `route_failure: fact_output_gate_missed` | fact tag (事実 / 推測 / 不明) なしで応答した |
| `route_failure: thin_source_route_missed` | thin_source route の選択を誤った |
| `route_failure: execution_assurance_missing` | gate / lint / wrapper への修復 cycle を忘れ文書だけで閉じた |
| `route_failure: type1_wait_contract_missing` | 解除条件 (wake_trigger / check_owner) の無い Type1 待ちを accepted / done にした |
| `route_failure: waiting_contract_missing` | waiting_contract なしで待機に入った |
| `route_failure: cmux_send_gate_missed` | cmux 送信の失敗形 (not_found / Enter 未投入等) で同じ経路を繰り返した |
| `route_failure: send_gate_missed` | pre_send_decision (判断根拠) なしで送信した |
| `route_failure: send_path_unconfirmed` | submit 意図の送信で verify-submit / read-screen 確認を省いた |
| `route_failure: liveness_stale` | 相手 surface の生存確認が古いまま送信・判断した |
| `route_failure: role_mismatch` | 宛先 surface の role が想定と不一致のまま進めた |
| `route_failure: new_surface_blocked` | 新規面 5 条件を満たさない file / rule / SSOT / workflow / axis / layer 作成 |
