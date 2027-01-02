---
name: lifecycle-states
description: 作業や案が、今どの状態で、次にどこへ動くか決める時
related: [lifecycle-mini, practice-diffusion, moves]
---

# 状態の移り変わり

| 状態 | 意味 | 次 |
|---|---|---|
| `input` | 入ってきたばかり、未分類 | triage |
| `triage` | 分類中。担当、価値、保存先を判定 | ready / park / discard / decision-needed |
| `ready` | 始める条件がそろった | active |
| `active` | 今動かす | done / blocked / park |
| `blocked` | 担当、Type1、外部、証拠の不足で止まった | escalate / self_resolve |
| `done` | 証拠つきで閉じた | absorbed / archived |
| `absorbed` | 現在地、決定、やることに反映済み | archived |
| `park` | 今はやらないが、再開の条件がある | retake |
| `discard` | 捨てた | 保管。消すのは安全な時だけ |
| `archived` | 履歴の保存 | 通常は読まない |
