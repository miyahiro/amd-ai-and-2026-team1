# amd-ai-and-2026-team1

ITインフラ障害解析AIエージェント用のリポジトリ。

## 目的

1. 顧客の曖昧な初回申告を、少数回の質問で必要情報へ変える
2. ログや文書を全文読みせず、必要な部分だけを切り取る
3. 解析結果を、根拠IDと出典付きで再現できる形に保つ
4. 怒っている顧客にも、誠意と配慮が伝わる文体で対応する

## プラグインの種類

| プラグイン | 位置づけ | 設計書 | 状況 |
|---|---|---|---|
| `it-infra-failure-analysis`（厳密版） | 統括役が3つのサブエージェントへ委譲し、正本ファイルで厳密に記録する。再開性と監査性が高い | [docs/design_full.md](docs/design_full.md) | あり |
| `it-infra-failure-analysis-lite`（簡易版） | 親エージェント1つが全工程を行い、記録は2ファイルにする。応答時間とトークンを減らす。重要案件だけ独立レビューを使う | [docs/design_simplified.md](docs/design_simplified.md) | 実装済み（0.1.0）。スキル単体のテストは [tests/results-lite.md](tests/results-lite.md) |

2つは併存し、互いに変更しない。簡易版を作る根拠は [docs/analysis/plugin-complexity-analysis.md](docs/analysis/plugin-complexity-analysis.md) にある。

## ファイルの役割

| パス | 役割 |
|---|---|
| [AGENTS.md](AGENTS.md) | このリポジトリで作業するエージェント向けの案内と作業ルール |
| [docs/design_full.md](docs/design_full.md) | 厳密版プラグインの設計書。目的、制約、流れ、スキルとエージェントの役割、記録の仕組み |
| [docs/design_simplified.md](docs/design_simplified.md) | 簡易版プラグインの設計書。厳密版との違い、削減した機能、残した規則、テスト方針 |
| [docs/analysis/](docs/analysis/) | 分析レポート。調査に基づく結果（現行構成の複雑さの分析など） |
| [docs/ideas/](docs/ideas/) | 検討中のアイデアと検討メモ |
| [docs/memo/](docs/memo/) | 設計や作業の途中で気づいた点、未決事項 |
| [docs/02-skill-quality-test-plan.md](docs/02-skill-quality-test-plan.md) | スキルの品質テスト計画（厳密版向け） |
| [plugins/it-infra-failure-analysis/](plugins/it-infra-failure-analysis/) | 厳密版プラグイン本体（スキル16本、エージェント3本）。導入と構成は [README](plugins/it-infra-failure-analysis/README.md)、構成図は [skill-map.svg](plugins/it-infra-failure-analysis/docs/skill-map.svg)、要員向けの案内は [staff-guide.md](plugins/it-infra-failure-analysis/docs/staff-guide.md) |
| [plugins/it-infra-failure-analysis-lite/](plugins/it-infra-failure-analysis-lite/) | 簡易版プラグイン本体（スキル5本、エージェント1本）。導入と構成は [README](plugins/it-infra-failure-analysis-lite/README.md) |
| [scripts/](scripts/) | スキル・エージェント定義の静的チェック |
| [tests/](tests/) | テストケース、資料（fixtures）、ワークスペース、結果 |
