---
name: not-in-fde
description: FDE に入れてはいけない物、隣の製品との境目を確かめる時
related: [what-is-fde, storage-map]
---

# FDE に入れない物

必要なら参照で指し、本文へ厚く戻しません。

- 生の議論、検討中のメモ、非公開の下書きの置き場
- 外部 AI の長い出力、外部への送信の記録
- その端末だけの実行状態
- 秘密情報
- 型の一覧、担当ごとの事情、例、過去の知見、詳しい方針（判断の動作のページには入れない）

FDE が太る主な原因は、動作、データ、方針、状態が同じ本文に混ざることです。

## 隣の製品

端末のアプリ、OS のサービス、avatar、音声の画面、ダウンロードするデータの束、通信の仕組みは、別の製品です。仕様の検討はそちらで行い、FDE は必要な時に adapter でつなぐだけです。

FDE に残すのは、AI どうしが連絡する時の約束だけです。`packet -> identity / consent -> data boundary -> evidence -> closure` に戻します。中身は[連絡の安全契約](../../ai-contact-safety-contract.md)、理由は [ADR-0003](../../decisions/ADR-0003-ai-contact-safety-contract.md) にあります。
