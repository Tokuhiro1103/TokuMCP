FROM python:3.12-slim

# uv install
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

# Install deps (cached layer)
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

# Copy source and data
COPY server.py ./
COPY src/ ./src/
COPY data/ ./data/
COPY rag_documents/ ./rag_documents/
COPY scripts/ ./scripts/
# chroma_data/ は .gitignore のためソースZIPに無い。ビルド時に ingest で生成する。
RUN mkdir -p chroma_data && uv run python scripts/ingest.py

ENV MCP_TRANSPORT=http
ENV PORT=8000

EXPOSE 8000

CMD ["uv", "run", "server.py", "http"]
