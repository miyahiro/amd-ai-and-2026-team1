# it-infra-failure-analysis プラグイン設計書

対象: [plugins/it-infra-failure-analysis](../plugins/it-infra-failure-analysis/)（OpenHands プラグイン、version 0.1.0）

## 1. 位置づけ

本プラグインは、ITインフラのサポートサービス用エージェントであり、**サポート要員が使用するサポート支援サービス**である。現在の対象はネットワーク障害の初動解析とする。

顧客がエージェントを直接使うことは想定しない。サポート要員が顧客の申告や受領資料をエージェントに渡し、エージェントが作る質問文・解析結果・報告書案を確認して利用する。

| 担当 | 役割 |
|---|---|
| 顧客 | 障害の申告、質問への回答、資料の提供（やり取りの相手はサポート要員） |
| サポート要員 | 申告と資料の投入、質問文と報告書の確認・修正・承認、顧客への送付 |
| 本プラグイン | 質問案の作成、資料の取り込みと解析、根拠の管理、仮説の検証、報告書案の作成 |

### 1.1 目的

1. 顧客の曖昧な申告を、少ない回数の質問で必要な情報へ変える
2. ログや文書を全文読みせず、必要な部分だけを切り取る
3. 解析結果を、根拠IDと出典付きで再現できる形に保つ

### 1.2 前提となる制約

- 本番環境へ接続せず、本番の機器や設定を変更しない
- 顧客への回答を自動送信しない。サポート要員の確認を経て送る
- 顧客名、IPアドレス、ホスト名、認証情報などを外部へ送らない
- 事実・推測・不明を区別し、根拠IDのない内容を事実として扱わない
- 再起動や設定変更などの対処案には、警告（影響範囲と承認条件）を添える

## 2. 全体の流れ

| 段階 | 内容 | 主なエージェント |
|---|---|---|
| 1. 初回受付 | 申告の整理、顧客への質問案の作成 | orchestrator-agent |
| 2. 資料取り込み・調査 | 原本の安全な展開、形式・期間・時刻表現の把握 | material-ingestion-agent、material-profiling-agent |
| 3. 解析 | 解析プログラムの整備、ログ集計と根拠登録、時系列整理、設定・文書・事例の調査 | tool-development-agent、log-analysis-agent、timeline-organizer、doc-investigator、case-researcher |
| 4. 検証・報告 | 反論による検証、品質の採点、報告書案の作成 | challenger、answer-quality-gate、reporter |

解析の状態と結果は、案件ごとのワークスペースに記録する。主な記録は次のIDで追跡する。

| ID | 対象 |
|---|---|
| `M-xxx` | 資料 |
| `E-xxx` | 根拠 |
| `H-xxx` | 仮説 |
| `Q-xxx` | 質問 |
| `D-xxx` | 判断 |

## 3. スキル一覧

定義場所は `plugins/it-infra-failure-analysis/skills/<スキル名>/SKILL.md`。全14スキル。

| 分類 | スキル | 目的 |
|---|---|---|
| 共通 | `workspace-conventions` | フォルダ、ID、正本、根拠、再開手順のルールを全工程で統一し、判断を会話の記憶だけに残さない |
| 共通 | `context-extraction` | ログや文書を全文読みせず、問いに必要な行・項目だけを有限件数で切り取り、LLMのコンテキスト上限を超えないようにする |
| 受付 | `intake-triage` | 最初の曖昧な申告を解析に必要な最小限の情報へ整理し、次に使うスキルと追加質問を決める |
| 受付 | `clarifying-questions` | 不足情報を原因候補の絞り込みに使える質問へ変え、内容・順序・優先度を決める |
| 受付 | `customer-intake-ux` | ITに詳しくない顧客でも答えられるよう、配慮のある短い質問文面と操作案内を作る |
| 資料 | `material-ingestion` | 原本を変えずにアーカイブを安全に展開し、資料台帳・ハッシュ・原本内パスを登録する |
| 資料 | `material-profiling` | 資料の種類、期間、件数、形式、文字コード、時刻表現を把握し、解析前の読み方を確定する |
| 解析 | `log-analysis` | 集計、時間帯分布、開始と終了の対応付け、異常開始点、偏りを調べ、根拠IDを付けて登録する |
| 解析 | `tool-development` | 解析プログラムをテスト付きで開発し、同じ入力から同じ結果を再現できるようにする |
| 解析 | `timeline-correlation` | 複数のログ・構成変更・申告症状を同じ時間軸に並べ、因果関係の候補を見つける |
| 解析 | `config-review` | 設定とログを照合し、既定値に依存している箇所と変更履歴との関係を洗い出す |
| 解析 | `knowledge-lookup` | マニュアル・公開情報・対応履歴を、機密情報を除いて調べ、出典付きで記録する |
| 検証 | `hypothesis-verification` | 仮説と反証を管理し、4つの判定基準（直接原因、発生の仕組み、定量的裏付け、時系列整合）で根本原因を判定する |
| 報告 | `reporting` | 事実・推測・不明を書き分け、根拠IDと危険操作の警告を付けた報告書を作る |

## 4. エージェント一覧

定義場所は `plugins/it-infra-failure-analysis/agents/<エージェント名>.md`。全11エージェント。

### 4.1 目的と使用スキル

| エージェント | 目的 | 使用スキル |
|---|---|---|
| `orchestrator-agent` | 解析全体の進行を管理する統括役。委任、並行制御、正本（`case/`）の更新、結果の統合を行う | `workspace-conventions`、`intake-triage`、`customer-intake-ux`、`clarifying-questions`、`context-extraction`、`timeline-correlation`、`knowledge-lookup`、`config-review`、`hypothesis-verification`、`reporting` |
| `material-ingestion-agent` | 受領資料を原本を保ったまま安全に展開し、台帳へ登録する。解析はしない | `workspace-conventions`、`material-ingestion`、`context-extraction` |
| `material-profiling-agent` | 資料の形式、期間、件数、時刻表現を把握し、後工程向けの読み方を整理する。原因推定はしない | `workspace-conventions`、`material-profiling`、`context-extraction` |
| `tool-development-agent` | 集計・構造化・時刻正規化のプログラムをテスト付きで整備する。結果の解釈はしない | `workspace-conventions`、`tool-development`、`context-extraction` |
| `log-analysis-agent` | ログを集計して異常開始点や偏りを調べ、根拠として登録する。原因は断定しない | `workspace-conventions`、`context-extraction`、`log-analysis`、`timeline-correlation`、`knowledge-lookup`、`config-review`、`hypothesis-verification` |
| `timeline-organizer` | 複数種類の事象を同じ時間軸に並べ、因果関係の候補を案として提出する | `workspace-conventions`、`timeline-correlation`、`context-extraction` |
| `doc-investigator` | 設定とログを照合し、既定値への依存を洗い出し、マニュアルで仕様を確認する | `workspace-conventions`、`config-review`、`knowledge-lookup` |
| `case-researcher` | 対応履歴から類似事例を探し、類似点と相違点を整理して記録する | `workspace-conventions`、`knowledge-lookup` |
| `challenger` | 結論を否定する立場から、見落とし、別の説明、時系列の矛盾、根拠の不足、対症療法の混入を検証する | `workspace-conventions`、`hypothesis-verification` |
| `answer-quality-gate` | 最終回答の前に候補原因の根拠と確信度を採点し、回答可否の案と追加調査・質問を提案する | `workspace-conventions`、`hypothesis-verification`、`reporting` |
| `reporter` | 根拠、仮説、影響、対処案、未確認事項を、サポート要員の確認に回せる報告書案にまとめる | `workspace-conventions`、`reporting` |

### 4.2 主な出力先

| エージェント | 主な出力先 |
|---|---|
| `orchestrator-agent` | `case/`、`share/` |
| `material-ingestion-agent` | `materials/manifest.md`、`workspace-data/` |
| `material-profiling-agent` | `materials/inventory.md`、`work/` |
| `tool-development-agent` | `programs/`、`work/` |
| `log-analysis-agent` | `case/evidence/`、`work/` |
| `timeline-organizer` | `work/` |
| `doc-investigator` | `case/evidence/`、`knowledge/` |
| `case-researcher` | `knowledge/` |
| `challenger` | `scratchpads/challenger/`、`case/evidence/` |
| `answer-quality-gate` | `work/` |
| `reporter` | `share/report/` |

`case/` の正本は `orchestrator-agent` だけが更新する。例外として `case/evidence/` には、他のエージェントも新しい根拠ファイルを追加できる（既存ファイルは上書きしない）。

## 5. 現状の課題

`orchestrator-agent` の定義と、プラグインの README、`docs/agents.md`、`docs/agent-orchestration.md` は、5エージェント構成のままになっている。次の6エージェントは定義ファイルがあるが、委任の条件と順序が統括側に定められていない。

- `timeline-organizer`
- `doc-investigator`
- `case-researcher`
- `challenger`
- `answer-quality-gate`
- `reporter`

このため、2章の段階3・4における6エージェントの配置は、各定義の役割から整理したものである。
