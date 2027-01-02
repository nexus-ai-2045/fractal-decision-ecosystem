# FDE Decisions

FDE の repo-local ADR 置き場。

決定は書いた時点の記録として残す。本文に出てくるファイルの一部（`ROADMAP.md`、`PUBLIC_READY.md`、`operating-card.md`、`search-orchestration.md`、`dependency-registry.md`、`ai-development-living-harness.md`、公開前の検査など）は、ここには入れていない。今の考え方と手順は [Wiki](../docs/wiki/index.md) にあり、昔のファイル名の行き先は[この表](../docs/wiki/old-files.md)で分かる。ADR-0002 と ADR-0008 も、外したファイルだけを扱うので入れていない。

## ルール

- ADR は `decisions/ADR-NNNN-short-title.md` 形式で保存する。
- 次番号は `python scripts\adr_next.py` で確認する。
- 見出しの下に `Status: accepted` か `Status: proposed` と、`Date: YYYY-MM-DD` を 1 行ずつ書く。行頭の `- ` や行末の空白は付けない。
- この一覧は、ADR の `Status` に合わせて「採用済み」か「提案中」の表に 1 回だけ載せる。ずれは `tests/test_decisions_index.py` が止める。
- 採用判断、採番ルール、公開境界、長期運用に残す決定をここへ置く。
- ADR は local evidence であり、public release、GitHub visibility 変更、外部送信、特許出願の承認ではない。

## 採用済みADR

| ADR | 決定 | レビュー観点 |
|---|---|---|
| [ADR-0001-development-card-adr-numbering.md](ADR-0001-development-card-adr-numbering.md) | 開発カード、ADR採番、local evidence の扱い | 実装判断と運用カード |
| [ADR-0003-ai-contact-safety-contract.md](ADR-0003-ai-contact-safety-contract.md) | AI contact safety contract | AI同士のcontactをFDE packet / consent / evidence / closureへ戻す抽象契約 |
| [ADR-0004-team-formation-orchestration-gate.md](ADR-0004-team-formation-orchestration-gate.md) | Team Formation / Orchestration Gate | 意思決定に必要なteam creator、delegate配役、return contract、adoption gate |
| [ADR-0005-public-env-independent-pointers.md](ADR-0005-public-env-independent-pointers.md) | Public package の pointer 環境非依存化 | capability key / absorbed / operator-local-adapter。物理 path 非掲載 |
| [ADR-0006-post-merge-cleanup-closeout.md](ADR-0006-post-merge-cleanup-closeout.md) | Post-merge cleanup を closeout 実行へ蒸留 | skill ではなく `scripts/post_merge_cleanup.py` が実行正本 |
| [ADR-0007-activity-evidence-consumer-contract.md](ADR-0007-activity-evidence-consumer-contract.md) | 本文を持たないActivity Evidence受領契約 | DB/FDE責務境界、private既定、validationと真実性の分離 |

## 提案中ADR

今は無い。
