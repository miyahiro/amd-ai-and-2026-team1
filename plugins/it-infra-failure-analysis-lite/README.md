# it-infra-failure-analysis-lite

ITインフラ障害の初動解析を、少ない応答時間とトークンで支える OpenHands プラグイン（簡易版）。利用者はサポート要員であり、顧客が直接使うことは想定しない。

厳密版の [it-infra-failure-analysis](../it-infra-failure-analysis/README.md) と併存する別のプラグインである。設計は [docs/design_simplified.md](../../docs/design_simplified.md) に定める。

## 特徴

- 親エージェント1つが、受付、資料の取り込み、解析、回答案の作成までを行う
- 記録は `case/case.md` と `case/findings.md` の2ファイル
- 回答は下書きとして出し、サポート要員が修正して送る
- 通常の案件は自己点検、**重要案件だけ**独立レビュー（`lite-review-agent`）を使う
- 同じセッションで続けることを前提とする

## 構成

```text
.plugin/plugin.json
agents/lite-review-agent.md      重要案件の独立レビュー（任意）
skills/lite-workflow/            進め方、記録、共通の規則
skills/lite-intake/              申告の整理、緊急度、質問と顧客向けの文面
skills/lite-material/            資料の登録、安全な展開、概要、必要な部分の抽出
skills/lite-analysis/            集計、時系列、設定と仕様の調査、根拠の記録
skills/lite-report/              仮説、判定、点検、回答案
```

| スキル | 役割 |
|---|---|
| [lite-workflow](skills/lite-workflow/SKILL.md) | 解析の流れ、重要案件の条件、記録の書式、要員への引き渡し、終了 |
| [lite-intake](skills/lite-intake/SKILL.md) | 申告の整理、緊急度、質問の作り方、顧客向けの文面 |
| [lite-material](skills/lite-material/SKILL.md) | 登録、安全な展開、概要調査、必要な部分だけを読む方法 |
| [lite-analysis](skills/lite-analysis/SKILL.md) | 集計、時系列、設定・仕様の調査、プログラム整備（例外）、根拠の書き方 |
| [lite-report](skills/lite-report/SKILL.md) | 仮説と判定基準、回答前の点検、回答案、危険操作の警告 |

| エージェント | 役割 |
|---|---|
| [lite-review-agent](agents/lite-review-agent.md) | 重要案件の回答前に、結論への反論と採点を行う |

厳密版とスキル名・エージェント名が重ならないよう、すべてに `lite-` を付けている。

## 導入と設定

### 通常の案件だけを使う場合

1. このプラグインのフォルダを `~/.agents/plugins/it-infra-failure-analysis-lite/` にコピーする
2. 画面の `Settings` → `Agent` でプロファイルを作り、`Tools` を `Choose tools` にして `terminal`、`file_editor`、`task_tracker` を選ぶ
3. `System prompt` を `Default + your instructions` にして、次の1行を追加する

```text
ITインフラ障害の解析では、最初に lite-workflow スキルを読み込み、その手順に従う。
```

### 重要案件のレビューも使う場合

上に加えて、次を行う。

1. このプラグインの `skills/` の中身を `~/.agents/skills/` にもコピーする（エージェント定義の `skills:` が、プラグイン内のスキルを参照できないため）
2. プロファイルの `Tools` に `task_tool_set` を加える

`task_tool_set` がない環境では、重要案件でも自己点検に切り替わる。厳密版のスキルと同じフォルダにコピーしても、名前は重ならない。

## 作業フォルダ

案件ごとのワークスペースに、次のフォルダとファイルを作る。

```text
AGENTS.md  materials/  workspace-data/  case/case.md  case/findings.md  work/  share/  programs/
```

書式は [lite-workflow](skills/lite-workflow/SKILL.md) に載せている。

## 検証

```bash
python scripts/check_skills.py plugins/it-infra-failure-analysis-lite/skills
python scripts/check_agents.py --agents-dir plugins/it-infra-failure-analysis-lite/agents --skills-dir plugins/it-infra-failure-analysis-lite/skills
```

## 守ること

- スキルとエージェントは日本語で書き、特定の分野に特化させない。テスト用の障害の情報も書かない
- `agents/` 内の `.md` はすべてエージェント定義として読み込まれるため、説明用の文書を置かない
- 実在の顧客名・IPアドレス・ホスト名・認証情報を書かない
