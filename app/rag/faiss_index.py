import json
from pathlib import Path
from uuid import UUID

import faiss
import numpy as np

from app.rag.chunker import TextChunk


class FaissIndexStore:
    def __init__(self, index_dir: str = "data/faiss"):
        self.index_dir = Path(index_dir)
        self.index_dir.mkdir(parents=True, exist_ok=True)

    def build(
        self,
        document_id: UUID,
        chunks: list[TextChunk],
        embeddings: list[list[float]],
        source_name: str,
    ) -> None:
        if not chunks:
            return

        vectors = np.array(embeddings, dtype="float32")
        faiss.normalize_L2(vectors)

        index = faiss.IndexFlatIP(vectors.shape[1])
        index.add(vectors)

        document_dir = self.index_dir / str(document_id)
        document_dir.mkdir(parents=True, exist_ok=True)

        faiss.write_index(index, str(document_dir / "index.faiss"))
        metadata = [
            {
                "document_id": str(document_id),
                "chunk_index": chunk.index,
                "source_name": source_name,
                "content": chunk.content,
            }
            for chunk in chunks
        ]
        (document_dir / "metadata.json").write_text(json.dumps(metadata), encoding="utf-8")

    def search(
        self,
        query_embedding: list[float],
        top_k: int = 4,
    ) -> list[dict]:
        results: list[dict] = []
        query = np.array([query_embedding], dtype="float32")
        faiss.normalize_L2(query)

        for document_dir in self.index_dir.iterdir() if self.index_dir.exists() else []:
            index_path = document_dir / "index.faiss"
            metadata_path = document_dir / "metadata.json"
            if not index_path.exists() or not metadata_path.exists():
                continue

            index = faiss.read_index(str(index_path))
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            scores, indexes = index.search(query, min(top_k, index.ntotal))

            for score, item_index in zip(scores[0], indexes[0], strict=False):
                if item_index < 0:
                    continue
                item = metadata[item_index]
                item["score"] = float(score)
                item["source"] = "faiss"
                results.append(item)

        return sorted(results, key=lambda item: item["score"], reverse=True)[:top_k]
