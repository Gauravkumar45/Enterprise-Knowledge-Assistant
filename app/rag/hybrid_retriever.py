from app.rag.bm25 import BM25Retriever
from app.rag.embeddings import OllamaEmbeddingClient
from app.rag.faiss_index import FaissIndexStore


class HybridRetriever:
    def __init__(
        self,
        chunk_repository,
        embedding_client: OllamaEmbeddingClient | None = None,
        faiss_store: FaissIndexStore | None = None,
    ):
        self.chunk_repository = chunk_repository
        self.embedding_client = embedding_client or OllamaEmbeddingClient()
        self.faiss_store = faiss_store or FaissIndexStore()

    def retrieve(self, question: str, top_k: int = 4) -> list[dict]:
        chunks = [
            {
                "document_id": str(chunk.document_id),
                "chunk_index": chunk.chunk_index,
                "source_name": chunk.source_name,
                "content": chunk.content,
            }
            for chunk in self.chunk_repository.list_chunks()
        ]

        bm25_results = BM25Retriever(chunks).search(
            question,
            top_k=top_k
        )

        query_embedding = self.embedding_client.embed_query(question)

        faiss_results = self.faiss_store.search(
            query_embedding,
            top_k=top_k
        )

        merged = {}

        for item in bm25_results + faiss_results:
            # Remove duplicate content
            content_key = item["content"].strip()

            existing = merged.get(content_key)

            if existing is None or item["score"] > existing["score"]:
                merged[content_key] = item

        results = sorted(
            merged.values(),
            key=lambda item: item["score"],
            reverse=True,
        )

        return results[:top_k]

    def retrieve_all(self) -> list[dict]:
        seen = set()
        results = []
    
        for chunk in self.chunk_repository.list_chunks():
        
            key = (
                chunk.source_name,
                chunk.chunk_index,
                chunk.content.strip()
            )
    
            if key in seen:
                continue
            
            seen.add(key)
    
            results.append(
                {
                    "document_id": str(chunk.document_id),
                    "chunk_index": chunk.chunk_index,
                    "source_name": chunk.source_name,
                    "content": chunk.content,
                }
            )
    
        return sorted(
            results,
            key=lambda x: x["chunk_index"]
        )