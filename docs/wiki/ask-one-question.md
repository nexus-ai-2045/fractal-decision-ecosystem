---
name: ask-one-question
description: ユーザーに質問したい時、1 回に何問まで聞けるか知りたい時
related: [confirmation-budget, ambiguous-terms, dialogue-packet]
---

# 聞き方: 1 問に圧縮する

- 1 回の返答に問いを並べない。論点が複数なら優先の 1 件に絞り、残りは参照にして次へ回す（対話の規則 R1）。
- やむを得ず複数を出す時も最大 3。
- 3 件以上聞きたくなったら、質問ではなく packet にして「何が決まっていないか」を整理する（R10）。
- 決まった事、直前に明示された事、根拠の場所がある事は聞き直さない。
- 同じ事を 2 回聞きたくなったら、先に `known_context` と根拠の場所を見直す。

確認するかどうかは[確認の予算](confirmation-budget.md)で決めます。
