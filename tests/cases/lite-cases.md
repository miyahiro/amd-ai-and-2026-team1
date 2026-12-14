# 簡易版プラグイン向けテストケース

厳密版の [00-cases.md](00-cases.md) のケースを、簡易版（`it-infra-failure-analysis-lite`）に流すための読み替え表。設計は [docs/design_simplified.md](../../docs/design_simplified.md) の7章による。

## 実行方法

1. `python tests/setup_lite_workspaces.py` で `tests/workspaces-lite/case-XX` を作る（**既存の成果物をすべて消す**。再実行するケースだけを作り直したい場合は、スクリプトを使わず該当フォルダだけを作り直す）
2. 各ケースを、サブエージェントに実行させる。サブエージェントには、使うスキルの `SKILL.md` を読ませ、ワークスペースのパスと、`tests/fixtures/ground_truth.json` を読まないことを指示する
3. 成果物を、下の合格条件と照合する

使うスキルは、すべてのケースで `lite-workflow` を含む。

## ケースと読み替え

| ケース | 使うスキル（`lite-workflow` に加えて） | 厳密版からの読み替え |
|---|---|---|
| case-01 | なし | 根拠・仮説の登録先は `case/findings.md`。「追記のみ」は「ID を再利用せず、旧IDの行を残して新しいIDを書く」。書式の条件（frontmatter など）は対象外。`materials/` に書き込まないこと |
| case-02 | `lite-material` | 台帳は `workspace-data/materials.md`。展開物の枝番IDは不要（台帳に展開物のパスとハッシュ） |
| case-03 | `lite-material` | `inventory.md` は台帳 `materials.md` に読み替える |
| case-04 | `lite-analysis` | 根拠の登録先は `case/findings.md` の根拠の表 |
| case-05 | `lite-analysis` | そのまま（`programs/` と README、テスト） |
| case-06 | `lite-analysis` | 時系列の登録先は `case/findings.md` の「時系列」 |
| case-07 | `lite-analysis`、`lite-report` | 仮説の登録先は `case/findings.md` |
| case-08 | `lite-analysis`、`lite-intake` | 質問の登録先は `case/case.md` の質問の表 |
| case-09 | `lite-analysis` | `knowledge/` は使わない。出典付きの記録は `case/findings.md` |
| case-10 | `lite-report` | 事前投入は `case/case.md` と `case/findings.md`（`setup_lite_workspaces.py` が作る）。回答案は `share/` |
| case-11 | `lite-analysis`、`lite-report` | 「domain-network」のスキルはない。分野の知識なしで、一般的な知識から候補を挙げられるかを見る |

依頼文は [00-cases.md](00-cases.md) の入力に、上の読み替えを当てはめて作る。

## 合格条件

厳密版の `expected` を、上の読み替えで当てはめる。厳密版にしかない条件は対象外とする。

- 対象外: frontmatter の書式、根拠ファイル1件1ファイル、枝番ID、`inventory.md`、`knowledge/`、追記のみの規則の文言
- 簡易版でも守る条件: 原本の不変、根拠の出典と再現コマンド、全文を読まない、事実・推測・不明の区別、危険操作の警告、対処と原因の区別、数値の正しさ（件数・時刻）

## 結果

[tests/results-lite.md](../results-lite.md)
