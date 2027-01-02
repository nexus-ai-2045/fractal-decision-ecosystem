---
name: external-code
description: OSS、外部のツール、パッケージ、binary を取り込む、または実行する前
related: [human-approval, fde-filter]
---

# 外部のコードと実行ファイルの信頼

読めることと、信用して実行できることは別の判断です。

| 形 | 確かめること |
|---|---|
| `source / script` | license と帰属の表示。要れば手元の smoke の後に候補へ |
| `package / binary` | 上に加え、来歴、release の署名か checksum、保守する人、更新の経路、隔離できるか。閉じなければ、隔離、読み取り専用、通信なしの試作まで |

- `reuse_permission` を置く。license、規約、リポジトリの表示が未確認なら、写す、同梱、公開、再配布へ進まない。
- 既に使っている実行ファイル（cmux など）も例外にしない。`trusted_existing_runtime` として根拠を残し、更新の時に同じ確認をやり直す。
- license 不明、独自の license、商用の制限、copyleft の影響、binary の来歴不明は、`needs-legal-or-policy-review` か `lab_sandbox_only`。

```text
external_artifact_trust_gate:
- source_url_or_path:
- artifact_form: source | script | package | binary | hosted_service | unknown
- reuse_permission: permissive | copyleft | noncommercial | proprietary | custom | unknown
- intended_use: read_reference | copy_snippet | vendor_source | install_package | run_binary | publish_derived
- provenance_evidence:
- license_evidence:
- attribution_required: yes | no | unknown
- sandbox_required: yes | no
- adoption_state: reference_only | adopt_source | lab_sandbox_only | hold | reject
```
