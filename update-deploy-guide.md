# アップデート・再デプロイ手順書

## 概要

コードやデータを変更した場合、同じ `gcloud run deploy` コマンドを再実行するだけで更新される。
既存のサービスが上書き更新され、URLは変わらない。

---

## 1. MCPサーバー（toku-portfolio-mcp）のアップデート

### どんなときに再デプロイが必要か

| 変更内容 | 再デプロイ必要？ | 理由 |
|---|---|---|
| RAGドキュメント（md）を修正・追加 | はい | ingest.pyがビルド時に実行される |
| JSONデータ（projects.json等）を修正 | はい | ファイルがDockerイメージに含まれる |
| Toolsのコードを修正・追加 | はい | Pythonコードが変わる |
| Resources / Prompts の修正・追加 | はい | 同上 |
| APIキーの変更 | はい | 環境変数の更新が必要 |
| レート制限値の変更 | はい | 環境変数の更新が必要 |

### 手順

```bash
# 1. プロジェクトディレクトリに移動
cd C:\Users\tokku\OneDrive\デスクトップ\Toku_MCP

# 2. コードやデータを修正

# 3. 再デプロイ（初回と同じコマンド）
gcloud run deploy toku-portfolio-mcp --source . --region australia-southeast1 --platform managed --allow-unauthenticated --set-env-vars MCP_TRANSPORT=http --set-env-vars MCP_API_KEY=dwY-APIキーをここに入れる --set-env-vars RATE_LIMIT_PER_MINUTE=30 --memory 2Gi --cpu 1 --timeout 300 --min-instances 0 --max-instances 3
```

所要時間: 約5〜8分（Dockerビルド + デプロイ）

### よくあるアップデート例

**プロジェクトを1つ追加したい場合:**
1. `data/public/projects.json` にエントリ追加
2. `rag_documents/04_projects.md` に説明追加
3. 再デプロイ

**スキルを追加したい場合:**
1. `data/public/skills.json` にエントリ追加
2. 再デプロイ

**RAGの回答精度を改善したい場合:**
1. `rag_documents/` のmdファイルを修正 or 新規ファイル追加
2. 再デプロイ（ingest.pyが自動で再実行される）

---

## 2. ポートフォリオサイト（Portfolio2）のアップデート

### どんなときに再デプロイが必要か

| 変更内容 | 再デプロイ必要？ | 理由 |
|---|---|---|
| UIの修正（コンポーネント変更） | はい | フロントエンドのコード変更 |
| プロジェクト詳細ページの追加 | はい | コンポーネント + データ変更 |
| 画像の追加・差し替え | はい | assetsがビルドに含まれる |
| スタイル（CSS/Tailwind）の変更 | はい | ビルドが必要 |
| チャットのシステムプロンプト変更 | はい | API Routeのコード変更 |
| APIキーの変更のみ | いいえ（※） | Cloud Runコンソールから環境変数だけ変更可能 |

※ 環境変数だけの変更は、Cloud Runコンソール（Web画面）から再デプロイなしで変更できる。

### 手順

```bash
# 1. プロジェクトディレクトリに移動
cd C:\Users\tokku\OneDrive\デスクトップ\Portfolio2\web

# 2. コードやデータを修正

# 3. 再デプロイ（初回と同じコマンド）
gcloud run deploy portfolio2 --source . --region australia-southeast1 --platform managed --allow-unauthenticated --set-env-vars ANTHROPIC_API_KEY=ここにAnthropicのAPIキー --set-env-vars MCP_SERVER_URL=https://toku-portfolio-mcp-361583238726.australia-southeast1.run.app --set-env-vars MCP_API_KEY=ここにMCPのAPIキー --memory 512Mi --cpu 1 --timeout 60 --min-instances 0 --max-instances 3
```

所要時間: 約3〜5分

---

## 3. 環境変数だけ変更したい場合（再デプロイ不要）

Cloud Runコンソールから変更できる。

1. https://console.cloud.google.com/run にアクセス
2. 対象のサービスをクリック
3. 「Edit & Deploy New Revision」をクリック
4. 「Variables & Secrets」タブで環境変数を編集
5. 「Deploy」をクリック

---

## 4. デプロイ状況の確認

### ターミナルから
```bash
# デプロイ済みサービス一覧
gcloud run services list --region australia-southeast1

# 特定サービスの詳細
gcloud run services describe portfolio2 --region australia-southeast1
gcloud run services describe toku-portfolio-mcp --region australia-southeast1
```

### ブラウザから
https://console.cloud.google.com/run でサービス一覧、ログ、メトリクスが見える。

---

## 5. ログの確認

問題が起きたときのデバッグ用。

```bash
# ポートフォリオのログ（直近50行）
gcloud run services logs read portfolio2 --region australia-southeast1 --limit 50

# MCPサーバーのログ（直近50行）
gcloud run services logs read toku-portfolio-mcp --region australia-southeast1 --limit 50
```

またはブラウザで:
https://console.cloud.google.com/logs

---

## 6. まとめ

基本的なワークフローは:

```
コード修正 → gcloud run deploy（同じコマンド再実行）→ 数分で反映
```

URLは変わらず、ダウンタイムもほぼゼロ（新しいリビジョンが準備できてからトラフィックが切り替わる）。
