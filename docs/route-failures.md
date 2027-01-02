# 失敗の型の一覧

作業が決めた流れから外れた時に記録する名前です。正本は `schemas/fde_route_failure.v1.schema.json` で、ずれは `scripts/fde_route_failure_check.py` が見つけます。

| 名前 | 何が起きたか |
|---|---|
| `route_failure: none` | 失敗なし。packet の既定値 |
| `route_failure: fde_boot_unread` | FDE の最初の判定を通らずに作業へ入った |
| `route_failure: over_triage_visible` | 小さい作業の内部判定を、毎回ユーザーへ表示した |
| `route_failure: full_trigger_missed` | 詳しい判定が要る作業を、軽い判定のまま進めた |
| `route_failure: human_judgment_ignored` | ユーザーの補正・違和感・目的の判断を取り込まず、下の作業を続けた |
| `route_failure: safety_gate_missed` | 安全・取り消せない操作・秘密情報の判定を飛ばした |
| `route_failure: main_thread_drift` | 本筋と戻り先から逸れたまま進めた |
| `route_failure: ssot_first_missed` | 正本と経路の担当を確かめず、経路の選択や新規実装へ入った |
| `route_failure: prior_art_missed` | 既存の資産を探さずに作り直した |
| `route_failure: resource_gate_missed` | token・時間・文脈の残りの判定を飛ばした |
| `route_failure: required_sufficient_gate_missed` | やりすぎ・足りなすぎ・抱え込みの判定を飛ばした |
| `route_failure: evidence_loop_skipped` | 到達・証拠・事実の区別を確かめる手順を省いた |
| `route_failure: verification_missing` | 実装や動作の検証を閉じずに完了とした |
| `route_failure: semantic_triage_missing` | 意味・本筋・既存資産・実行順を整理せずに次へ進んだ |
| `route_failure: fact_output_gate_missed` | 事実・推測・不明の区別なしで答えた |
| `route_failure: thin_source_route_missed` | 薄い情報源から始める経路の選択を誤った |
| `route_failure: execution_assurance_missing` | 検査や自動化への修復を忘れ、文書だけで閉じた |
| `route_failure: type1_wait_contract_missing` | 解除の条件と確認する担当の無い承認待ちを、受理や完了とした |
| `route_failure: waiting_contract_missing` | 何を待つかの約束なしで待機に入った |
| `route_failure: cmux_send_gate_missed` | 端末への送信に失敗した形のまま、同じ経路を繰り返した |
| `route_failure: send_gate_missed` | 送る根拠の判断なしで送信した |
| `route_failure: send_path_unconfirmed` | 送信の意図があるのに、届いたことの確認を省いた |
| `route_failure: liveness_stale` | 相手が動いているかの確認が古いまま、送信や判断をした |
| `route_failure: role_mismatch` | 宛先の役割が想定と違うまま進めた |
| `route_failure: new_surface_blocked` | 条件を満たさない新しい file・規則・正本・手順を作った |
