---
name: case-records
description: 案件の正本（case/）と質問（share/questions/）を、情報が得られるたびに更新し、セッション開始時に反映漏れを照合するスキル。正本を更新する統括役が、作業の開始時、戻り値やサポート要員の連絡を受けたとき、回答案・質問案を作ったとき、中断・終了するときに使う。
---

# 案件記録の管理

会話のコンテキストはセッションの終了や要約で失われる。判断に必要な情報を正本へ漏れなく残し、新しいセッションでも記録だけで状況を復元できるようにする。

フォルダの境界、ID、根拠の書き方は `../workspace-conventions/SKILL.md` に従う。各ファイルの書式は `../workspace-conventions/references/templates.md` を使う。

## 1. 再開時の照合

作業の開始時（新しいセッション、中断からの再開を含む）に行う。

1. `AGENTS.md` → `case/case.md` → `case/status.md` → `case/hypotheses.md` → `share/questions/`（未回答と新規回答）の順に読む。
2. このスキルのフォルダにある `scripts/reconcile.py` をワークスペースルートで実行し、反映漏れを照合する。終了コードと結果への対応は `references/reconciliation.md` に従う。スクリプトは次の項目を確認する。根拠ファイルの本文は読まない。

| 項目 | 反映漏れと判断する状態 |
|---|---|
| 根拠 | `E-xxx` が `case/hypotheses.md`、`case/timeline.md`、`case/decisions.md` のどこからも参照されていない |
| 質問 | 回答欄に記入があるのに、状態が `draft` または `open` のまま |
| 依頼 | `case/status.md` の `requests` にある依頼の出力ファイルがすでにある |
| レビュー | `work/review-*.md` のパスが `case/decisions.md` から参照されていない |
| 更新日時 | 根拠の `created` が `case/status.md` の `updated` より新しい |

3. 反映漏れは、通常の作業より先に「2. 正本の更新」の規則で反映する。
4. 内容が不完全で反映できないもの（中断した依頼の途中の出力など）は、`case/status.md` の「保留」に記録し、必要なら同じ依頼をやり直す。
5. `case/timeline.md`、`case/evidence/`、資料台帳は、必要なときにIDを指定して読む。`scratchpads/` は、正本だけでは判断を復元できない場合に限って読む。

## 2. 正本の更新

### 更新の規則

- 正本は段階の終わりにまとめてではなく、情報が得られるたびに更新する。
- 戻り値を1件受け取るごとに、次の依頼を出す前、また次の段階へ進む前に反映する。並行して依頼した場合も、全件がそろうのを待たない。
- 新しい `E-xxx` は、必ず `case/hypotheses.md`、`case/timeline.md`、`case/decisions.md` のいずれかから参照する。どの仮説にも関係しない場合は、その旨を `case/decisions.md` に記録する。
- レビュー結果の判断を `case/decisions.md` に記録するときは、レビュー結果のファイルパス（`work/review-*.md`）を添える。
- 正本を更新したら、`case/status.md` の `updated`、次のアクション、再開ポイントも更新する。
- 段階（`stage`）、更新日時（`updated`）、調査の繰り返し回数（`iteration`）、進行中の依頼（`requests`）は `case/status.md` のフロントマターだけに書き、本文に重ねて書かない。日時はタイムゾーン付きの ISO 8601 形式にする。
- 新しい入力（顧客の回答や資料）を受けたら、`case/status.md` の `iteration` を0に戻す。仮説を立てて調べるたびに1を加える。

### 出来事ごとの更新先

段階は `orchestrator-agent` の「解析の流れ」の段階を指す。統括役が自分で判断したこと、依頼したことも、受け取った情報と同じく記録する。

| 段階 | 出来事 | 更新するもの |
|---:|---|---|
| 1 | 顧客の回答を受けた | `share/conversation/` と `case/case.md` に原文と解析用の言い換え（`Q-xxx` を付ける）。関係する仮説と判断を見直し、`Q-xxx` を `answered`（不要なら `withdrawn`）に変える |
| 1 | 資料を受け取った | 「作業を依頼した」と同じく、`material-agent` への依頼を `case/status.md` の `requests` に記録 |
| 1 | 資料の取り込みが完了した | `case/case.md` の資料欄に資料IDを追加し、依頼を `case/status.md` の `requests` から外して「完了済み」に記録する |
| 2 | 緊急度と影響範囲を判断した | `case/status.md` の緊急度。暫定対処やエスカレーションを提示した場合は、内容と理由を `case/decisions.md` に記録 |
| 3 | 仮説を立てた | `case/hypotheses.md` に新しい `H-xxx`（状態は `open`）と、推定した部位とその根拠。`case/status.md` の `iteration` に1を加える |
| 3〜5 | 作業を依頼した | `case/status.md` の `requests` に、依頼先、問い、入力の資料ID、出力パス、割り当てたIDを記録（再開時の照合に使う） |
| 4 | 調査・解析の結果を受けた | `case/hypotheses.md` の支持・反証・状態・前回からの変更、`case/timeline.md`（時系列の案がある場合）、依頼を `case/status.md` の `requests` から外して「完了済み」に記録する |
| 4、8 | 仮説を棄却・確定した、棄却した仮説を再開した | `case/hypotheses.md` の状態と前回からの変更。判断と根拠IDを `case/decisions.md` に記録 |
| 5 | レビュー結果を受けた | `case/decisions.md` の回答可否と理由（レビュー結果のパス付き）、`case/hypotheses.md` |
| 6 | 回答案・質問案を作った | `share/report/` の回答案（種類を明記）、`share/questions/` の新しい `Q-xxx`（状態は `draft`）、`case/status.md` の直近の回答の種類（未送付） |
| 7 | サポート要員から連絡を受けた | 「4. サポート要員からの連絡」に従う |
| 8 | 出した回答を訂正する | 訂正版の回答案を `share/report/` に新しく作り（旧版は消さない）、訂正の理由と根拠IDを `case/decisions.md` に記録 |
| 8 | 終了した | 終了の種類と、サポート要員の確認を得たことを `case/decisions.md` に記録し、`case/status.md` の `stage` を `closed` にする。解決の場合は事例を `knowledge/` に残す |
| 随時 | 作業を中断する | `case/status.md` の完了済み・`requests`・未実行、生成したファイル、再開ポイント |

## 3. 質問の状態

`share/questions/Q-xxx.md` の `status` は、`draft` → `open` → `answered` の順に進める。

| 状態 | 意味 | 変える時点 |
|---|---|---|
| `draft` | 作成済みで、顧客へ未送付 | 質問を作成したとき |
| `open` | 送付済みで回答待ち、または回答を受けたが正本へ未反映 | サポート要員から送付の報告を受けたとき |
| `answered` | 回答を正本へ反映済み | 回答を正本へ反映し終えたとき |
| `withdrawn` | 不要になった | 不要と判断したとき。理由を `case/decisions.md` に記録する |

- サポート要員が回答欄に記入しただけでは、状態を変えない。
- 送付の報告がないまま `draft` の質問への回答が届いた場合は、送付済みとみなして `open` を経て反映する。

## 4. サポート要員からの連絡

| 連絡 | 記録すること |
|---|---|
| そのまま送付した | 送付した `Q-xxx` を `draft` から `open` に変え、`case/status.md` の「直近の回答の種類」に送付済みと記録する |
| 文面を修正して送付した | 修正後の文面を送付版として保存し（元の案は消さない）、「そのまま送付した」と同じく記録する |
| 内容の変更を求めた（質問の削除、原因の主張の変更など） | 判断を `case/decisions.md` に記録し、段階6へ戻る。原因の主張が変わる場合は段階5のレビューからやり直す |
| 送付を見送った | 理由を `case/decisions.md` に記録し、不要になった `Q-xxx` は `withdrawn` にする |
| 方針の指示（送り方の変更、調査の優先度など） | 指示内容を `case/decisions.md` に記録し、影響する次のアクションを `case/status.md` に反映する |

## 完了条件

- 受け取った戻り値と連絡が、すべて正本へ反映されている。
- すべての `E-xxx` が、正本のいずれかから参照されている。
- `case/status.md` の `updated`、次のアクション、再開ポイントが最新である。
- `scripts/reconcile.py` の終了コードが0である。
- 回答欄に記入がある質問の状態が、`answered` または `withdrawn` になっている。
