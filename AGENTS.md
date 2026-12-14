# AGENTS.md

このリポジトリで作業するエージェント向けの案内。

## プロジェクト概要

ITインフラ障害の初動解析を支援する OpenHands プラグインを開発するリポジトリ。
利用者はサポート要員であり、顧客がエージェントを直接使うことは想定しない。

## 主要な場所

| パス | 内容 |
|---|---|
| [docs/design_full.md](docs/design_full.md) | 厳密版の設計書。目的、制約、全体の流れ、エージェントとスキルの役割 |
| [docs/design_simplified.md](docs/design_simplified.md) | 簡易版（`it-infra-failure-analysis-lite`）の設計書 |
| [docs/memo/](docs/memo/) | 作業中に気づいた点、未決事項 |
| [plugins/it-infra-failure-analysis/](plugins/it-infra-failure-analysis/) | IT インフラのサポート支援用 OpenHands プラグイン本体（厳密版） |
| [plugins/it-infra-failure-analysis-lite/](plugins/it-infra-failure-analysis-lite/) | 簡易版プラグイン本体（スキルとエージェントに `lite-` を付ける） |
| `plugins/it-infra-failure-analysis/skills/` | スキル定義（`<スキル名>/SKILL.md`） |
| `plugins/it-infra-failure-analysis/agents/` | カスタムエージェント定義（1エージェント1ファイル） |
| `scripts/` | スキル・エージェント定義の静的チェック |
| `tests/` | テスト用の資料とワークスペース |

## 作業前に読むもの

1. [docs/design_full.md](docs/design_full.md)
2. [plugins/it-infra-failure-analysis/README.md](plugins/it-infra-failure-analysis/README.md)

## 作業ルール

- ドキュメント、スキル、エージェント定義は日本語で書く。
- スキルとエージェントは特定の分野（ネットワークなど）に特化させない。テスト用の障害の情報も書かない。
- 設計を変える変更は、対象のプラグインの設計書（厳密版は [docs/design_full.md](docs/design_full.md)、簡易版は [docs/design_simplified.md](docs/design_simplified.md)）も合わせて更新する。
- `agents/` 内の `.md` はすべてエージェント定義として読み込まれるため、説明用の文書を置かない。
- スキルから別のスキルは、`../` のパスではなく名前で参照する（「`<名前>` スキル」、ファイルは「`<名前>` スキルの `references/...`」）。
- スキルやサンプルに、実在の顧客名・IPアドレス・ホスト名・認証情報を書かない。IPアドレスは文書用（RFC 5737）かプライベートアドレスを使う。
- 文字コードは UTF-8（BOM なし）、改行は LF。
