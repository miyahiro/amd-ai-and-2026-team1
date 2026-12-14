# it-infra-failure-analysis

ITインフラ障害の初動解析を支える OpenHands プラグイン。

![スキル構成図](docs/skill-map.svg)

## 目的

ITインフラ障害の初動解析を、次の3つの柱で支える。

1. 顧客の曖昧な申告を、少数回の質問で必要情報へ変える
2. ログや文書を全文読みせず、必要な部分だけを切り取る
3. 解析結果を、根拠IDと出典付きで再現できる形に保つ

## スキル構成

| 順番 | スキル | 役割 |
|---|---|---|
| 0 | [intake-triage](skills/intake-triage/SKILL.md) | 初回申告を整理し、緊急度と追加質問を決める |
| 1 | [customer-intake-ux](skills/customer-intake-ux/SKILL.md) | 操作手順だけで答えられる短い質問文を、誠意と配慮のある文体で作る |
| 2 | [workspace-conventions](skills/workspace-conventions/SKILL.md) | フォルダ、ID、根拠、再開手順の共通ルールを定める |
| 3 | [material-ingestion](skills/material-ingestion/SKILL.md) | 原本を変えずに安全に展開し、台帳へ登録する |
| 4 | [material-profiling](skills/material-profiling/SKILL.md) | 資料の形式、期間、時刻表現を把握する |
| 5 | [context-extraction](skills/context-extraction/SKILL.md) | 必要な行・項目だけを有限件数で切り取る |
| 6 | [log-analysis](skills/log-analysis/SKILL.md) | 集計、対応付け、異常開始点と根拠登録を行う |
| 7 | [tool-development](skills/tool-development/SKILL.md) | 標準コマンドで済まない解析に限り、再現可能なプログラムとテストを整備する |
| 8 | [clarifying-questions](skills/clarifying-questions/SKILL.md) | 質問の内容、順序、優先度を決める |
| 9 | [timeline-correlation](skills/timeline-correlation/SKILL.md) | 複数のログ・構成変更・申告症状を同じ時間軸に並べ、因果関係の候補を見つける |
| 10 | [knowledge-lookup](skills/knowledge-lookup/SKILL.md) | マニュアル・公開情報・対応履歴を、出典付き・機密を除いた形で調べる |
| 11 | [config-review](skills/config-review/SKILL.md) | 設定とログを照合し、既定値に依存している箇所と変更履歴を洗い出す |
| 12 | [hypothesis-verification](skills/hypothesis-verification/SKILL.md) | 仮説と反証を台帳で管理し、根本原因を判定基準（4点）で判定する |
| 13 | [reporting](skills/reporting/SKILL.md) | 事実・推測・不明を書き分け、危険操作に警告を付けた報告書を作る |
| 14 | [case-records](skills/case-records/SKILL.md) | 正本と質問の状態を情報が得られるたびに更新し、再開時に反映漏れを照合する（統括役が使う） |
| 15 | [orchestration](skills/orchestration/SKILL.md) | 状態を判断して各エージェントへ依頼し、質問案と回答案を作る（統括役が使う） |

## 使い方

### 1. 初回申告だけの段階

次の6スキルだけを使う。

1. `orchestration`
2. `workspace-conventions`
3. `case-records`
4. `intake-triage`
5. `customer-intake-ux`
6. `clarifying-questions`

この段階では、原因を推定しない。怒っている顧客にも誠意が伝わる質問で、必要情報を揃える。運用側は、エージェントが作った質問文の確認と承認だけを行う。

### 2. 資料が届いた段階

次のスキルを追加で使う。

1. `material-ingestion`
2. `material-profiling`
3. `context-extraction`
4. `log-analysis`
5. `tool-development`（標準コマンドで済まない場合だけ）

資料を原本ごと保存し、必要な部分だけを切り取って解析する。

### 3. 原因を特定して報告する段階

次のスキルを追加で使う。

1. `timeline-correlation`
2. `knowledge-lookup`
3. `config-review`
4. `hypothesis-verification`
5. `reporting`

事象を時間軸に並べ、マニュアルと設定で裏付けを取り、仮説を判定基準で確かめてから報告書にまとめる。報告書は人が確認してから顧客へ送る。

## フォルダ構成

```
it-infra-failure-analysis/
├── .plugin/
│   └── plugin.json      # プラグインのメタ情報（必須）
├── agents/              # カスタムエージェント定義（1エージェント1ファイル）
│   └── <エージェント名>.md
├── skills/
│   └── <スキル名>/
│       ├── SKILL.md     # スキル本体。必ず最初に読む
│       ├── assets/      # 顧客へ送る文面や集計依頼の雛形
│       └── references/  # 詳細な手順や判断基準
├── docs/                # 人間向けの補助資料（構成図、社員向けガイド）
└── README.md
```

## カスタムエージェント

サポート要員と会話するエージェントが**統括役**になる。統括役は `orchestration` スキルに従い、次の3エージェントへ作業を依頼する。

| エージェント | 役割 |
|---|---|
| [material-agent](agents/material-agent.md) | 資料の取り込みと概要調査 |
| [analysis-agent](agents/analysis-agent.md) | ログ解析、解析プログラム、時系列、設定・文書・事例の調査 |
| [review-agent](agents/review-agent.md) | 結論への反論と、回答前の品質採点 |

解析の流れ、回答の種類、終了条件は [orchestration](skills/orchestration/SKILL.md) に定義している。
目的と使用スキルの一覧は、[設計書](../../docs/design_full.md)にまとめている。

## 導入と設定

OpenHands（Agent Canvas、SDK 1.67.0）では、次の3つが必要になる。

### 1. プラグインとスキルを配置する

| コピー元 | コピー先 |
|---|---|
| このプラグインのフォルダ | `~/.agents/plugins/it-infra-failure-analysis/` |
| このプラグインの `skills/` の中身 | `~/.agents/skills/` |

スキルを2か所に置くのは、エージェント定義の `skills:` がプラグイン内のスキルを参照できず、ユーザーまたはプロジェクトのスキルフォルダから名前を解決するためである。置かないと、エージェントは登録されない（ログに `Skipping plugin agent` が出る）。プラグインを更新したら、`~/.agents/skills/` も更新する。

### 2. エージェントプロファイルを作る

画面の `Settings` → `Agent` で、このプラグイン用のプロファイルを作る。

| 項目 | 設定 |
|---|---|
| `Tools` | `Choose tools` にして、`task_tool_set`、`terminal`、`file_editor`、`task_tracker` と、そのほか使いたいツールを選ぶ |
| `System prompt` | `Default + your instructions` にして、下の1行を追加する |

```text
ITインフラ障害の解析では、最初に orchestration スキルを読み込み、その手順に従う。
```

サブエージェントは、統括役が持つツールしか使えない。`terminal` や `file_editor` を外すと、委譲できなくなる。

### 3. 動作を確認する

作成したプロファイルで新しい会話を始め、ログに `Skipping plugin agent` が出ないことと、資料を渡したときに `material-agent` へ依頼することを確認する。

## カスタムエージェントの追加

`agents/` に `<エージェント名>.md` を1つ作る。先頭のフロントマターに `name`、`description`、`tools`、`skills` を書き、本文にエージェントへの指示を書く。

```markdown
---
name: log-analyst
description: 届いたログから異常開始点を特定し、根拠IDを付けて報告するエージェント
tools:
  - terminal
  - file_editor
skills:
  - workspace-conventions
  - log-analysis
---

# ログ解析エージェント

`workspace-conventions` の規則に従い、`log-analysis` を使って解析する。
```

- `tools` を書かないと、コマンド実行もファイルの読み書きもできない。
- 追加したエージェントは、`orchestration` スキルの「依頼先」にも書く。
- `agents/` 内の `.md` はすべてエージェント定義として読み込まれるため、説明用の文書はここに置かない。

## SDK から読み込む場合

```python
from openhands.sdk.plugin import Plugin

plugin = Plugin.load("plugins/it-infra-failure-analysis")
```

`plugin.skills` を `AgentContext(skills=...)` に渡すと、エージェントがスキルを使えるようになる。

## 補助資料

- [社員向けガイド](docs/staff-guide.md)
- [顧客へのトーン規則](skills/customer-intake-ux/references/tone.md)
- [質問順序の設計規則](skills/clarifying-questions/references/question-flow.md)
- [利用環境の推定規則](skills/clarifying-questions/references/device-inference.md)
- [状態ファイルの雛形](skills/workspace-conventions/references/templates.md)
