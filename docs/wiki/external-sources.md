---
name: external-sources
description: FDE の外にある規則、報告、外部 AI のレビューを根拠にしたくなった時
related: [duplicate-proposal, registry-rules, external-code]
---

# 外の情報源を根拠にする前に

外の規則、報告、受け箱、担当の規則、外部 AI のレビューは、直接の根拠にしません。先に次のどれかに分けます。一覧に無い物も、根拠として直接採りません。

| `closure_class` | 意味 | 扱い | `action` |
|---|---|---|---|
| `absorbed` | 要点が FDE の中にある | 中のページを読む。元は通常読まない | `use_internal_snapshot` |
| `external-authority` | 正本が FDE の外にある | [一覧](registry-rules.md)の key を通し、要る部分だけ読む | `read_external_authority` |
| `unabsorbed_candidate` | 戻すべきかもしれないが未採否 | 採る前に、監査の報告か Type1 のレビューへ | `type1_review` |
| `not_fde` | 担当だけの物、報告、過去の証拠 | FDE に入れない | `ignore` |
| `stale` | 古い、矛盾、置き換え済み | 入口から外す | `cleanup` |
| `already-adopted` | 提案の全項目が、もう FDE の中にある | 新しい判断にせず閉じる（[重複の提案](duplicate-proposal.md)） | `close_duplicate_proposal` |

```text
external_ssot_closure_gate:
- source_pointer:
- registry_key:
- closure_class:
- action:
```
