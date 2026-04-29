# toku-portfolio-mcp

Tokuの経歴・スキル・プロジェクト情報をMCPサーバーとして公開するプロジェクトです。  
コンセプトは「自分自身をAPIとして公開する」。

## 技術スタック

- Python 3.11+
- FastMCP (`mcp[cli]`)
- ChromaDB (PersistentClient)
- sentence-transformers (`intfloat/multilingual-e5-base`)
- uv

## セットアップ

1. 依存をインストール

```bash
uv sync
```

2. RAGドキュメントをChromaDBへ投入

```bash
uv run python scripts/ingest.py
```

3. サーバー起動

```bash
uv run python server.py
```

## Claude Desktop接続設定例

```json
{
  "mcpServers": {
    "toku-portfolio": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/toku-portfolio-mcp", "server.py"]
    }
  }
}
```

## 利用可能な機能

### Tools
- `search_about_toku`
- `get_projects`
- `get_project_detail`
- `get_skills`
- `get_work_history`
- `check_skill_match`

### Resources
- `portfolio://profile`
- `portfolio://resume`
- `portfolio://projects/{project_id}`

### Prompts
- `interview_toku`
- `evaluate_fit`
- `summarize_toku`
