from uuid import UUID

from app.rag.chunker import RecursiveChunker
from app.rag.embeddings import OllamaEmbeddingClient
from app.rag.exceptions import EmptyDocumentError
from app.rag.faiss_index import FaissIndexStore
from app.rag.normalizer import normalize_text
from app.rag.parser import DocumentParser


class DocumentProcessor:
    def __init__(
        self,
        repository,
        storage_service,
        parser: DocumentParser | None = None,
        chunker: RecursiveChunker | None = None,
        embedding_client: OllamaEmbeddingClient | None = None,
        faiss_store: FaissIndexStore | None = None,
    ):
        self.repository = repository
        self.storage_service = storage_service
        self.parser = parser or DocumentParser()
        self.chunker = chunker or RecursiveChunker()
        self.embedding_client = embedding_client or OllamaEmbeddingClient()
        self.faiss_store = faiss_store or FaissIndexStore()

    def process(self, document_id: UUID) -> None:
        document = self.repository.get(document_id)
        if document is None:
            raise ValueError("Document not found")

        self.repository.update_status(document, "PROCESSING")

        try:
            content = self.storage_service.download(document.object_key)
            parsed_text = self.parser.parse(document.filename, content)
            normalized_text = normalize_text(parsed_text)
            if not normalized_text:
                raise EmptyDocumentError("Document contains no extractable text.")

            chunks = self.chunker.split(normalized_text)
            if not chunks:
                raise EmptyDocumentError("Document contains no extractable text.")

            embeddings = self.embedding_client.embed_documents(
                [chunk.content for chunk in chunks]
            )

            self.faiss_store.build(
                document.id,
                chunks,
                embeddings,
                source_name=document.filename,
            )
            self.repository.replace_chunks(document, chunks)
            self.repository.update_status(document, "INDEXED")
        except Exception:
            self.repository.update_status(document, "FAILED")
            raise
