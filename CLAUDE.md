# TokuMCP — Claude 向けガイド

Toku Sakemi の経歴・スキル・プロジェクトを返す MCP サーバー（Python / FastMCP）。RAG（ChromaDB + `intfloat/multilingual-e5-base`）による検索ツールも持つ。主な利用者はポートフォリオサイトのチャットで、「自分自身を API として公開する」がコンセプト。

## 関連リポジトリ

| リポジトリ | ローカル | 役割 |
|---|---|---|
| Tokuhiro1103/TokuMCP（ここ） | `C:\Users\tokku\PrivateProject\Toku_MCP` | RAG + MCP サーバー |
| Tokuhiro1103/Portfolio2 | `C:\Users\tokku\PrivateProject\Portfolio_v2` | サイト本体・チャット API（Next.js） |

- ポートフォリオの `web/lib/mcp-client.ts` が、`Authorization: Bearer <MCP_API_KEY>` を付けて `/mcp`（Streamable HTTP）を呼ぶ。
- ポートフォリオの `web/app/api/chat/route.ts` にも、ツール定義が手書きで重複している。ツールを変えるときは、そちらも確認する。
- Cloud Run（`australia-southeast1`）のサービス名は `toku-portfolio-mcp`。

## 構成とコマンド

```bash
uv sync
uv run python scripts/ingest.py   # rag_documents/ を ChromaDB に登録する（chroma_data/ を作る）
uv run python server.py           # stdio で起動
uv run python server.py http      # HTTP で起動（/mcp）
uv run pytest
```

- `server.py` … 起動処理とミドルウェアの組み立て
- `src/tools/` `src/resources/` `src/prompts/` … MCP のツール、リソース、プロンプト
- `src/rag/` … 埋め込みモデルと ChromaDB
- `src/security/` … 認証、レート制限、アクセスログ、個人情報フィルター
- `data/public/*.json` … ツールが返す構造化データ
- `rag_documents/*.md` … RAG に登録する文章
- `Dockerfile` … イメージをビルドするときに ingest を実行する

## 作業ルール

### ドキュメントを必ず更新する（学習用）
ユーザーが後から読み返して学ぶための記録。**修正のたびに更新する**。

- `docs/issues.md` … 見つけた問題の一覧
  - 新しい問題を見つけたら追記する
  - 直したら「状態」を更新する
- `docs/changelog.md` … 修正の記録。作業ごとに 1 エントリを**末尾に**追加する（古い順）
  - 「何を」だけでなく「なぜ問題だったか」「なぜこの直し方にしたか」「どう確認したか」「学びポイント」を書く
- 書き方は `docs/README.md` に従う。日本語で、専門用語には短い説明を付ける。

### 公開してよい情報
- `data/public/` と `rag_documents/` の内容は、チャットを通して誰でも読める。
- 生年月日、詳しい住所、電話番号、メールアドレス、ビザ、給与などは入れない。どこまで公開するかはユーザーに確認する。

### 秘密情報
- API キーやトークンは、docs やコミットに一部分でも書かない。
- `.env` はコミットしない。

### プロジェクトと経歴のデータ（ポートフォリオと二重に持っている）
- プロジェクトの ID はポートフォリオの slug と同じにする。ID を変えたら `src/projects_data.py` の `RENAMED_PROJECT_IDS` に古い ID を足す。
- `data/public/projects.json` や `work_history.json` を変えたら、ポートフォリオ側も同じように直し、`uv run python scripts/check_portfolio_sync.py --portfolio ../Portfolio_v2/web` でずれがないことを確かめる。

### コミットとデプロイ
- コミットとプッシュは、ユーザーに頼まれたときだけ行う。段階ごとに 1 コミットにまとめる。
- コミットの前に `uv run pytest` を通す。
- `rag_documents/` を変えたら ingest を実行し直し、検索で期待する結果が返るかを確認する。
- 両方のリポジトリにまたがる変更では、次を守る。
  - こちら（MCP）を先にデプロイする。
  - 変更は、古いポートフォリオから呼んでも壊れない形にする（ツール名や引数を消すときは特に注意する）。
  - 両方の `docs/` に記録する。

### 進め方
全体の計画は、Portfolio_v2 の `docs/README.md` の「アップデート計画」に書いてある。
