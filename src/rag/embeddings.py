from __future__ import annotations

from typing import Iterable, List, Sequence, Union

from sentence_transformers import SentenceTransformer  # pyright: ignore[reportMissingImports]

import numpy as np  # pyright: ignore[reportMissingImports]


class E5EmbeddingFunction:
    """
    ChromaDB互換のEmbeddingFunction実装。

    - embed_documents(texts: list[str]) -> list[list[float]]
    - embed_query(input=...) / embed_query(text=...) どちらの呼び出しにも対応
    - name() -> str
    """

    def __init__(self, model_name: str = "intfloat/multilingual-e5-base") -> None:
        self.model = SentenceTransformer(model_name)

    def __call__(self, input: Sequence[str]) -> List[np.ndarray]:
        """
        ChromaDBのEmbeddingFunctionプロトコル準拠。

        `validate_embedding_function()` が `__call__(self, input)` の引数名を厳密に検査するため、
        引数名を `input` にしている。
        """
        prefixed = [f"query: {text}" for text in input]
        vectors = self.model.encode(prefixed, normalize_embeddings=True)
        vectors_arr = np.asarray(vectors)
        if vectors_arr.ndim == 1:
            vectors_arr = vectors_arr.reshape(1, -1)
        # Chromaが期待する Embeddings は「埋め込みベクトル列」なので List[np.ndarray] にする
        return [vectors_arr[i] for i in range(vectors_arr.shape[0])]

    def embed_documents(self, texts: Iterable[str]) -> List[np.ndarray]:
        """ChromaDB がドキュメント埋め込みで呼び出す入口。"""
        return self(input=list(texts))

    def embed_query(
        self,
        input: Union[str, Sequence[str]] = "",  # Chroma側が input=... で渡してきても受けられるようにする
        **_: object,
    ) -> List[np.ndarray]:
        """ChromaDB がクエリ埋め込みで呼び出す入口。"""
        if isinstance(input, str):
            texts = [input]
        else:
            texts = list(input)
        # 1件でも List のまま返す（Chroma側で Sequence として扱われるため）
        return self(input=texts)

    def name(self) -> str:
        return "intfloat/multilingual-e5-base"

