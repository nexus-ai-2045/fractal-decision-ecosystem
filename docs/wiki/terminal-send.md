---
name: terminal-send
description: 別の作業場所や担当の端末エージェント（cmux など）へ依頼を送る時
related: [user-input-safety, delivery-receipt]
---

# 端末の担当へ送る

記憶だけで端末を叩きません。先に key `cmux-reference` か[外部 AI の手順](external-file-loop.md)を `route_authority` として確かめます。

- 正式な依頼と返答は、ファイルに残る prompt と合図を使う。依頼のファイル（`--message-file`）、`--workspace`、`--surface` を指定し、`--preflight` と `--postflight-lines` に当たる前後の確認を付ける。
- 生の `cmux send` や `cmux send-key` は通常使わない。使えるのは、ユーザーが明示したすぐの操作、試し書き、緊急の復旧だけ。その時も `workspace` と `surface` を両方指定し、送信と Enter を同じ相手に順に行う。
- `send` は入力欄に置くだけで、実行ではない。端末の読み取り、事後の確認、画面の写しで、入力欄に残っていないことと結果を確かめる。
- `Surface is not a terminal`、`not_found`、Enter の未投入、入力欄の残りは `cmux_send_gate_missed`。同じ経路を繰り返さず、wrapper、`workspace` と `surface` の指定、ファイル経由へ変える。
- 役と生存の自動の確認は FDE に直書きせず、利用者側の解決の道具、既存の lock、流れにつなぐ。

| 段階 | 証拠 |
|---|---|
| `delivered` | 対象の `message_file` を含む `userPrompt` |
| `accepted` | 同じ `workstream_id` の `Read` か `toolUse` |
| `result_written` | `Write` |
| `done` | `stop`、またはファイルでの返答がある |

送達は、まず `feed.list` と `workstream_id` の追跡で見ます。画面の読み取りは、prompt の詰まり、権限の画面、画面の妨げの時だけです。記録の形は[端末の送信の packet](terminal-packet.md)にあります。
