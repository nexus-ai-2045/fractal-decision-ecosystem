---
name: terminal-packet
description: 端末の担当へ送る時の、記録の項目を書く時
related: [terminal-send]
---

# 端末への送信の packet

```text
cmux_lane_send_gate:
- route_authority:
- target_workspace:
- target_surface:
- role_resolution: resolved | pending | mismatch
- liveness_check: ok | stale | absent | unknown
- send_mode: file_signal | wrapper_direct | raw_user_explicit | scratch
- preflight: done | skipped_with_reason
- submit_verified: yes | no | unknown
- feed_trace:
  - command:
  - delivered: yes | no | unknown
  - accepted: yes | no | unknown
  - result_written: yes | no | unknown
  - done: yes | no | unknown
  - workstream_id:
- postflight: terminal_read | receipt_file | screenshot | not_done
- route_failure: none | cmux_send_gate_missed | liveness_stale | role_mismatch
```

## 連絡の封筒

担当どうしの連絡は、本文の良し悪しより封筒を先に見ます。

```text
from:
to:
intent:
force_level:
reply_mode:
return_path:
evidence:
closure_rule:
```
