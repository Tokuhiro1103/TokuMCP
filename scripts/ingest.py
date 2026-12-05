from __future__ import annotations

from pathlib import Path

from src.config import RAG_DIR
from src.rag.chroma_client import collection_space, rebuild_collection
from src.rag.chunking import chunk_markdown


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
        for idx, chunk in enumerate(chunk_markdown(content)):
            ids.append(f"{file_path.stem}-{idx}")
            docs.append(chunk.text)
            metas.append(
                {
                    "source": file_path.name,
                    "heading": chunk.heading,
                    "category": infer_category(file_path.name),
                }
            )

    rebuild_collection(ids=ids, documents=docs, metadatas=metas)
    print(f"Ingested {len(docs)} chunks from {len(files)} files (distance: {collection_space()}).")


if __name__ == "__main__":
    main()
