from __future__ import annotations

from typing import Any

import chromadb

from src.config import CHROMA_COLLECTION, CHROMA_PATH
from src.rag.embeddings import E5EmbeddingFunction

_embedding_function = E5EmbeddingFunction()
_client = chromadb.PersistentClient(path=str(CHROMA_PATH))

# Cosine distance: score = 1 - distance is then the cosine similarity
# (1 = same meaning, 0 = unrelated). The distance type is fixed when a
# collection is created, so changing it requires rebuild_collection().
_COLLECTION_CONFIG = {"hnsw": {"space": "cosine"}}


def _create_collection():
    return _client.get_or_create_collection(
        name=CHROMA_COLLECTION,
        embedding_function=_embedding_function,
        configuration=_COLLECTION_CONFIG,
    )


_collection = _create_collection()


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
                "score": round(1 - float(dist), 4),
            }
        )
    return output


def rebuild_collection(
    ids: list[str], documents: list[str], metadatas: list[dict[str, Any]]
) -> None:
    """
    Replace the whole collection with these chunks.

    Upserting alone would leave chunks behind when a document gets shorter or
    is deleted, so the collection is dropped and created again.
    """
    global _collection
    _client.delete_collection(CHROMA_COLLECTION)
    _collection = _create_collection()
    _collection.add(ids=ids, documents=documents, metadatas=metadatas)


def collection_space() -> str:
    """Distance type of the current collection (for checks and debugging)."""
    config = _collection.configuration_json or {}
    return (config.get("hnsw") or {}).get("space", "?")
