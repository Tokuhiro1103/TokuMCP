from __future__ import annotations

from typing import List, Sequence, Union

import numpy as np  # pyright: ignore[reportMissingImports]
from sentence_transformers import SentenceTransformer  # pyright: ignore[reportMissingImports]

MODEL_NAME = "intfloat/multilingual-e5-base"


class E5EmbeddingFunction:
    """
    ChromaDB-compatible embedding function for multilingual-E5.

    E5 was trained with a prefix that says what each text is:
      - "passage: " for text stored in the index (documents)
      - "query: "   for the search text
    Using the wrong prefix weakens retrieval, so the two entry points differ:
      - Chroma calls `__call__` when documents are added / upserted
      - Chroma calls `embed_query` when it runs a query (query_texts=...)
    """

    def __init__(self, model_name: str = MODEL_NAME) -> None:
        self.model = SentenceTransformer(model_name)

    def _encode(self, texts: Sequence[str], prefix: str) -> List[np.ndarray]:
        vectors = np.asarray(
            self.model.encode([f"{prefix}{t}" for t in texts], normalize_embeddings=True)
        )
        if vectors.ndim == 1:
            vectors = vectors.reshape(1, -1)
        # Chroma expects a list of vectors
        return [vectors[i] for i in range(vectors.shape[0])]

    def __call__(self, input: Sequence[str]) -> List[np.ndarray]:
        """Documents. (Chroma checks that this parameter is literally named `input`.)"""
        return self._encode(list(input), "passage: ")

    def embed_query(self, input: Union[str, Sequence[str]] = "", **_: object) -> List[np.ndarray]:
        """Search text. Accepts one string or a list; always returns a list."""
        texts = [input] if isinstance(input, str) else list(input)
        return self._encode(texts, "query: ")

    def name(self) -> str:
        return MODEL_NAME
