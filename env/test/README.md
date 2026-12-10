# プラグインのローカルテスト環境

`plugins/it-infra-failure-analysis` を読み込んだ OpenHands（Agent Canvas）を起動する。

## 起動と停止

リポジトリのルートで実行する。

```powershell
docker compose -f env/test/docker-compose.yaml up -d      # 起動
docker compose -f env/test/docker-compose.yaml logs -f    # ログ
docker compose -f env/test/docker-compose.yaml down       # 停止（設定と会話履歴は残る）
docker compose -f env/test/docker-compose.yaml down -v    # 停止して設定と会話履歴も削除
```

画面は <http://localhost:8000/canvas>。初回は画面の設定で LLM のモデルと API キーを登録する。

続けて、[プラグインの README](../../plugins/it-infra-failure-analysis/README.md) の「2. エージェントプロファイルを作る」に従ってプロファイルを作り、そのプロファイルで会話を始める。プラグインとスキルの配置は compose ファイルが行う。

## テストケースの用意

`env/test/workspace/` がコンテナの `/projects` になる。`tests/workspaces/` には過去の実行結果が含まれるため、丸ごとコピーせず、`tests/fixtures/` の資料だけを置く。例（case-02）:

```powershell
New-Item -ItemType Directory -Force env/test/workspace/case-02/materials
Copy-Item tests/fixtures/sample_archive.zip env/test/workspace/case-02/materials/
```

画面の `Open Workspace` で `/projects/case-02` を選んでから会話を始める。指示文は [tests/cases/README.md](../../tests/cases/README.md)、合格条件は [tests/cases/00-cases.md](../../tests/cases/00-cases.md) を使う。
やり直すときは、ケースのフォルダを削除して作り直す。

`tests/fixtures/ground_truth.json`（正解値）は `workspace/` に置かない。

## プラグインの変更

プラグインは読み取り専用でマウントしているため、ホストで編集した内容がコンテナからも見える。反映には新しい会話を始める。反映されない場合は `restart` する。

## 設定

必要に応じて、起動前に環境変数で変更する。

| 変数 | 既定値 | 内容 |
|---|---|---|
| `HOST_PORT` | `8000` | ホスト側のポート |
| `AGENT_CANVAS_TAG` | `latest` | イメージのタグ |
| `LOG_LEVEL` | `INFO` | agent server のログレベル |
