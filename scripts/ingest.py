from __future__ import annotations

from pathlib import Path

from src.config import RAG_DIR
from src.rag.chroma_client import upsert_documents


def chunk_text(text: str, chunk_size: int = 700, overlap: int = 120) -> list[str]:
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = max(0, end - overlap)
    return chunks


def infer_category(file_name: str) -> str:
    if "project" in file_name:
        return "projects"
    if "skill" in file_name:
        return "skills"
    if "career" in file_name or "history" in file_name:
        return "career"
    return "general"


def main() -> None:
    docs: list[str] = []
    ids: list[str] = []
    metas: list[dict[str, str]] = []

    files = sorted(Path(RAG_DIR).glob("*.md"))
    for file_path in files:
        content = file_path.read_text(encoding="utf-8")
        chunks = chunk_text(content)
        for idx, chunk in enumerate(chunks):
            ids.append(f"{file_path.stem}-{idx}")
            docs.append(chunk)
            metas.append(
                {
                    "source": file_path.name,
                    "category": infer_category(file_path.name),
                }
            )

    upsert_documents(ids=ids, documents=docs, metadatas=metas)
    print(f"Ingested {len(docs)} chunks from {len(files)} files.")


if __name__ == "__main__":
    main()
