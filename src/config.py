from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "public"
RAG_DIR = BASE_DIR / "rag_documents"
CHROMA_PATH = Path(os.getenv("CHROMA_PATH", str(BASE_DIR / "chroma_data")))
CHROMA_COLLECTION = os.getenv("CHROMA_COLLECTION", "toku_public")
DEFAULT_TOP_K = int(os.getenv("TOP_K", "5"))

# Phase 2
MCP_TRANSPORT = os.getenv("MCP_TRANSPORT", "stdio")  # stdio | http
PORT = int(os.getenv("PORT", "8000"))
# Strip so a trailing newline from Secret Manager / shell piping doesn't break auth.
MCP_API_KEY = os.getenv("MCP_API_KEY", "").strip()
# Per client IP. Every chat visitor reaches this server through the portfolio's
# server (one client), and one chat question makes about 4-6 MCP requests, so this
# is the whole site's budget. Per-visitor limits live in the portfolio (SEC-09).
RATE_LIMIT_PER_MINUTE = int(os.getenv("RATE_LIMIT_PER_MINUTE", "120"))
# Number of proxies in front of the app that append to X-Forwarded-For.
# Cloud Run (run.app URL) = 1. Set 0 to ignore the header (direct exposure).
TRUSTED_PROXY_HOPS = int(os.getenv("TRUSTED_PROXY_HOPS", "1"))
# Host header values the HTTP server accepts (DNS rebinding protection), comma-separated,
# e.g. "toku-portfolio-mcp-xxxxx.a.run.app". localhost is always allowed.
ALLOWED_HOSTS = [h.strip() for h in os.getenv("MCP_ALLOWED_HOSTS", "").split(",") if h.strip()]
# Lock out an IP for AUTH_LOCKOUT_SECONDS after AUTH_MAX_FAILURES wrong keys
# within AUTH_FAILURE_WINDOW_SECONDS (slows down key guessing, SEC-08).
AUTH_MAX_FAILURES = int(os.getenv("AUTH_MAX_FAILURES", "5"))
AUTH_FAILURE_WINDOW_SECONDS = int(os.getenv("AUTH_FAILURE_WINDOW_SECONDS", "600"))
AUTH_LOCKOUT_SECONDS = int(os.getenv("AUTH_LOCKOUT_SECONDS", "900"))


def load_json(filename: str) -> Any:
    path = DATA_DIR / filename
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)
