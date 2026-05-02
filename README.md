# toku-portfolio-mcp

An MCP server that exposes Toku's career, skills, and project information.  
The idea is to **publish yourself as an API**.

## Tech stack

- Python 3.11+
- FastMCP (`mcp[cli]`) — Streamable HTTP / stdio
- ChromaDB (PersistentClient)
- sentence-transformers (`intfloat/multilingual-e5-base`)
- uv / uvicorn (HTTP mode)

## Prerequisites

- **Local RAG:** run `scripts/ingest.py` to build `chroma_data` before starting the server (first time, or after changing `rag_documents/`).
- **Docker / Cloud Run:** the `Dockerfile` runs ingest during the image build to create the vector store.

## Setup

1. Install dependencies

```bash
uv sync
```

2. Environment variables (optional)

Create a `.env` from `.env.example` if you want `uv run` to load values automatically.

3. Ingest RAG documents into ChromaDB (local development)

```bash
uv run python scripts/ingest.py
```

4. Start the server

The default transport is **stdio** when `MCP_TRANSPORT` is unset or set to `stdio`.

```bash
uv run python server.py
```

For HTTP mode, see the next section.

---

## Phase 2: HTTP (Streamable HTTP)

With `MCP_TRANSPORT=http`, the server exposes Streamable HTTP on `/mcp`.

### Environment variables (summary)

| Variable | Description |
|----------|-------------|
| `MCP_TRANSPORT` | `stdio` (default) or `http` |
| `PORT` | Listen port (default `8000`; Cloud Run may inject `8080`, etc.) |
| `MCP_API_KEY` | **Required.** Validated via `Authorization: Bearer <key>` |
| `RATE_LIMIT_PER_MINUTE` | Per-client-IP request cap (default `30`) |
| `CHROMA_PATH`, etc. | See `.env.example` |

### Run HTTP locally (PowerShell example)

```powershell
$env:MCP_API_KEY="your-secret-key-here"
uv run python server.py http
```

### Phase 2 features

- **Authentication:** every HTTP request must send `Authorization: Bearer <MCP_API_KEY>` (401 if missing or wrong).
- **Rate limiting:** per IP (first hop of `X-Forwarded-For` when present). Returns 429 when exceeded.
- **Access logs:** JSON lines on stdout (works well with Cloud Logging).
- **Accept header:** compatibility shim for Streamable HTTP (`EnsureStreamableHttpAcceptMiddleware`).

### Streamable HTTP notes (curl / clients)

You need the session handshake (`mcp-session-id` + `initialize`). A single `tools/list` call alone may fail.

### Local smoke test (PowerShell)

1) Obtain a session ID (even on 400, `mcp-session-id` may be returned)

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

2) Send `initialize` (attach `mcp-session-id` on subsequent requests)

```powershell
$init = '{ "jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"local","version":"0"}} }'
Invoke-WebRequest -Uri http://localhost:8000/mcp -Method POST `
  -Headers @{ "Content-Type"="application/json"; "Authorization"="Bearer your-secret-key-here"; "mcp-session-id"=$session } `
  -Body $init -UseBasicParsing
```

3) `tools/list` (200 with tool list)

```powershell
Invoke-WebRequest -Uri http://localhost:8000/mcp -Method POST `
  -Headers @{ "Content-Type"="application/json"; "Authorization"="Bearer your-secret-key-here"; "mcp-session-id"=$session } `
  -Body '{ "jsonrpc":"2.0","id":2,"method":"tools/list" }' -UseBasicParsing
```

### Cloud Run / production host (DNS rebinding)

FastMCP may enforce Host checks aimed at localhost; a production URL can return **421 / Invalid Host**.

This repo's HTTP mode uses **`HostRewriteMiddleware`** in `server.py` to rewrite `Host` to `localhost:<PORT>` so the MCP stack works on Cloud Run.

Alternatively, you can pass **`TransportSecuritySettings`** into `FastMCP` (explicit `allowed_hosts` or disabling protection).

### Docker / Cloud Run (overview)

- **Dockerfile:** `uv sync` → copy app and data → **generate `chroma_data` via `ingest`** → `uv run server.py http`.
- **Deploy:** e.g. `gcloud run deploy <service> --source . --region <region> ...` and set `MCP_TRANSPORT=http`, `MCP_API_KEY`, `RATE_LIMIT_PER_MINUTE`, etc.
- **Artifact Registry:** the Cloud Build service account may need `roles/artifactregistry.writer`.
- **Cold start:** heavy embedding load at startup; consider `min-instances` or tuning rate limits.

---

## Claude Desktop examples

### stdio (local)

```json
{
  "mcpServers": {
    "toku-portfolio": {
      "command": "uv",
      "args": ["run", "--directory", "C:\\path\\to\\toku-portfolio-mcp", "server.py"]
    }
  }
}
```

Adjust the path for your machine (`/path/to/...` on macOS / Linux).

### Remote (HTTPS + Streamable HTTP)

Field names depend on your Claude Desktop version. Configure the **HTTPS MCP endpoint URL** (e.g. `https://<service>.run.app/mcp`) and ensure **`Authorization: Bearer <MCP_API_KEY>`** can be sent. Check the official docs for “Remote MCP” for your release.

---

## Capabilities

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

---

## Troubleshooting (HTTP)

| Symptom | Likely cause |
|---------|----------------|
| 421 / Invalid Host | Host validation vs production URL (mitigated here with `HostRewriteMiddleware`) |
| 401 | Missing `MCP_API_KEY` or invalid `Authorization` header |
| 429 | Too many requests from one IP for `RATE_LIMIT_PER_MINUTE` |
| Long waits | Cold start from scale-to-zero + model loading |

---

## Security note

Do not commit `MCP_API_KEY`. Use environment variables or a secret manager.
