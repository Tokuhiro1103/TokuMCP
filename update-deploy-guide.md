# アップデート・再デプロイ手順書（MCP サーバー: toku-portfolio-mcp）

ポートフォリオ（portfolio2）の手順は、Portfolio2 リポジトリの `update-deploy-guide.md` にある。

## 概要

コードやデータを変更したら、下の `gcloud run deploy` を再実行すれば更新される。URL は変わらない。

API キーは **Secret Manager** に保存し、`--set-secrets` で渡す。コマンドや手順書にキーを直接書かない。

| 名前 | 種類 | 中身 |
|---|---|---|
| `MCP_API_KEY` | シークレット `mcp-api-key` | Bearer キー（ポートフォリオ側と同じシークレットを使う） |
| `MCP_TRANSPORT` | 環境変数 | `http` |
| `RATE_LIMIT_PER_MINUTE` | 環境変数 | 1 分あたりの上限（IP ごと） |
| `TRUSTED_PROXY_HOPS` | 環境変数（省略可） | 手前にあるプロキシの数。Cloud Run は 1（初期値） |

### どんなときに再デプロイが必要か

| 変更内容 | 理由 |
|---|---|
| `rag_documents/` の追加・修正 | ビルド時に `scripts/ingest.py` が実行され、ベクトル DB が作り直される |
| `data/public/*.json` の修正 | ファイルが Docker イメージに含まれる |
| ツール・リソース・プロンプトのコード | Python のコードが変わる |
| キーや環境変数の変更 | 新しいリビジョンで読み込む必要がある |

## デプロイ

```powershell
cd C:\Users\tokku\PrivateProject\Toku_MCP

gcloud run deploy toku-portfolio-mcp `
  --source . `
  --region australia-southeast1 `
  --platform managed `
  --allow-unauthenticated `
  --set-env-vars "MCP_TRANSPORT=http,RATE_LIMIT_PER_MINUTE=30" `
  --set-secrets "MCP_API_KEY=mcp-api-key:latest" `
  --memory 2Gi --cpu 1 --timeout 300 --min-instances 0 --max-instances 3
```

所要時間: 約5〜8分（Docker のビルドとデプロイ）

- `--set-env-vars` と `--set-secrets` は、**指定した内容で全部置き換える**。
- ツール名や引数を変えたときは、こちらを先にデプロイする。そのうえで、古いポートフォリオから呼んでも壊れないことを確認する。

## キーを変更する

```powershell
python -c "import secrets,sys; sys.stdout.write(secrets.token_urlsafe(32))" | gcloud secrets versions add mcp-api-key --data-file=-
```

キーはポートフォリオと共通なので、変えたら **MCP → ポートフォリオの順に両方を**再デプロイする。

## 状況とログの確認

```powershell
gcloud run services describe toku-portfolio-mcp --region australia-southeast1
gcloud run services logs read toku-portfolio-mcp --region australia-southeast1 --limit 50
```
