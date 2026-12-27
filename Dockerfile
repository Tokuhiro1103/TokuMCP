FROM python:3.12-slim

# uv install (pinned: "latest" could change the build from one day to the next)
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv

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

# The embedding model was downloaded into the image by ingest above. At runtime,
# use only that copy: no request to the Hugging Face Hub on every start.
ENV HF_HUB_OFFLINE=1
ENV TRANSFORMERS_OFFLINE=1

ENV MCP_TRANSPORT=http
ENV PORT=8000

EXPOSE 8000

# Run the virtualenv's Python directly. `uv run` re-checks and rebuilds the
# project on every start (about 5 seconds), although the image is already built.
CMD ["/app/.venv/bin/python", "server.py", "http"]
