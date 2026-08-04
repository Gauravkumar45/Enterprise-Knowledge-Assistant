from sqlalchemy.orm import Session
from app.models.document import Document
from app.models.document_chunk import DocumentChunk

class DocumentRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, document: Document) -> Document:
        self.db.add(document)
        self.db.commit()
        self.db.refresh(document)
        return document

    def get(self, document_id):

        return (
            self.db.query(Document)
            .filter(Document.id == document_id)
            .first()
        )

    def update_status(self, document: Document, status: str) -> Document:
        document.status = status
        self.db.add(document)
        self.db.commit()
        self.db.refresh(document)
        return document

    def replace_chunks(self, document: Document, chunks) -> None:
        (
            self.db.query(DocumentChunk)
            .filter(DocumentChunk.document_id == document.id)
            .delete()
        )

        for chunk in chunks:
            self.db.add(
                DocumentChunk(
                    document_id=document.id,
                    chunk_index=chunk.index,
                    content=chunk.content,
                    source_name=document.filename,
                )
            )

        self.db.commit()

    def list_chunks(self) -> list[DocumentChunk]:
        return (
            self.db.query(DocumentChunk)
            .join(Document, Document.id == DocumentChunk.document_id)
            .filter(Document.status == "INDEXED")
            .all()
        )
