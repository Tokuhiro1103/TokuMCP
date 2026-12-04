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
RATE_LIMIT_PER_MINUTE = int(os.getenv("RATE_LIMIT_PER_MINUTE", "30"))
# Number of proxies in front of the app that append to X-Forwarded-For.
# Cloud Run (run.app URL) = 1. Set 0 to ignore the header (direct exposure).
TRUSTED_PROXY_HOPS = int(os.getenv("TRUSTED_PROXY_HOPS", "1"))


def load_json(filename: str) -> Any:
    path = DATA_DIR / filename
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)
