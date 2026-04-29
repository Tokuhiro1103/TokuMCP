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

## HTTPモード（Phase 2）

```bash
# 例: PowerShell
$env:MCP_API_KEY="your-secret-key-here"
uv run python server.py http
```

### ローカル疎通（PowerShell例）

Streamable HTTP は **セッションID + initialize** のハンドシェイクが必要です。

1) セッションIDを取得（400になるが `mcp-session-id` ヘッダーが返る）

```powershell
$resp = $null
try {
  $resp = Invoke-WebRequest -Uri http://localhost:8000/mcp -Method POST `
    -Headers @{ "Content-Type"="application/json"; "Authorization"="Bearer your-secret-key-here" } `
    -Body '{ "jsonrpc":"2.0","method":"tools/list","id":1 }' -UseBasicParsing
} catch {
  $resp = $_.Exception.Response
}
$session = $resp.Headers["mcp-session-id"]
$session
```

2) initialize を送る（以降のリクエストに `mcp-session-id` を付ける）

```powershell
$init = '{ "jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"local","version":"0"}} }'
Invoke-WebRequest -Uri http://localhost:8000/mcp -Method POST `
  -Headers @{ "Content-Type"="application/json"; "Authorization"="Bearer your-secret-key-here"; "mcp-session-id"=$session } `
  -Body $init -UseBasicParsing
```

3) tools/list（200でツール一覧が返る）

```powershell
Invoke-WebRequest -Uri http://localhost:8000/mcp -Method POST `
  -Headers @{ "Content-Type"="application/json"; "Authorization"="Bearer your-secret-key-here"; "mcp-session-id"=$session } `
  -Body '{ "jsonrpc":"2.0","id":2,"method":"tools/list" }' -UseBasicParsing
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
