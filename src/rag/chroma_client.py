from __future__ import annotations

from typing import Any

import chromadb

from src.config import CHROMA_COLLECTION, CHROMA_PATH
from src.rag.embeddings import E5EmbeddingFunction

_embedding_function = E5EmbeddingFunction()
_client = chromadb.PersistentClient(path=str(CHROMA_PATH))
_collection = _client.get_or_create_collection(
    name=CHROMA_COLLECTION,
    embedding_function=_embedding_function,
)


def query_public_collection(query: str, top_k: int = 5) -> list[dict[str, Any]]:
    result = _collection.query(
        query_texts=[query],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )
    docs = result.get("documents", [[]])[0]
    metas = result.get("metadatas", [[]])[0]
    distances = result.get("distances", [[]])[0]
    output: list[dict[str, Any]] = []
    for doc, meta, dist in zip(docs, metas, distances):
        output.append(
            {
                "document": doc,
                "metadata": meta or {},
                "score": 1 - float(dist),
            }
        )
    return output


def upsert_documents(
    ids: list[str], documents: list[str], metadatas: list[dict[str, Any]]
) -> None:
    _collection.upsert(ids=ids, documents=documents, metadatas=metadatas)
