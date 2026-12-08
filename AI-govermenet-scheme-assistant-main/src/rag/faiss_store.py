import json

import faiss
import numpy as np

from src.embeddings.embedder import Embedder
from src.utils.config import FAISS_INDEX_PATH, FAISS_METADATA_PATH


class FAISSStore:
    def __init__(self, index_path=FAISS_INDEX_PATH, metadata_path=FAISS_METADATA_PATH):
        self.index_path = index_path
        self.metadata_path = metadata_path
        self.embedder = Embedder()
        self.index = None
        self.metadata = []
        self._load()

    def _load(self):
        if self.index_path.exists() and self.metadata_path.exists():
            self.index = faiss.read_index(str(self.index_path))
            self.metadata = json.loads(self.metadata_path.read_text(encoding="utf-8"))

    def build(self, chunks: list[dict]):
        texts = [chunk["text"] for chunk in chunks]
        embeddings = self.embedder.encode(texts).astype("float32")
        if embeddings.ndim == 1:
            embeddings = embeddings.reshape(1, -1)
        self.index = faiss.IndexFlatIP(embeddings.shape[1])
        self.index.add(embeddings)
        self.metadata = chunks
        faiss.write_index(self.index, str(self.index_path))
        self.metadata_path.write_text(json.dumps(chunks, ensure_ascii=False, indent=2), encoding="utf-8")

    def search(self, query: str, top_k: int = 5):
        if self.index is None:
            return []
        query_embedding = self.embedder.encode([query]).astype("float32")
        if query_embedding.ndim == 1:
            query_embedding = query_embedding.reshape(1, -1)
        scores, indices = self.index.search(query_embedding, min(top_k, self.index.ntotal))
        results = []
        for score, index in zip(scores[0], indices[0]):
            if index >= 0:
                result = dict(self.metadata[index])
                result["score"] = float(score)
                results.append(result)
        return results
