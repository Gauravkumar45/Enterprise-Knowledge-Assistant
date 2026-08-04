from app.models.document import Document
from app.rag.document_processor import DocumentProcessor

class DocumentService:

    def __init__(
        self,
        repository,
        upload_service,
    ):
        self.repository = repository
        self.upload_service = upload_service

    def upload_document(
        self,
        file,
        user_id,
    ):

        object_name = self.upload_service.upload(file)

        document = Document(
            filename=file.filename,
            stored_filename=object_name,
            object_key=object_name,
            bucket_name=self.upload_service.bucket_name,
            content_type=file.content_type or "application/octet-stream",
            file_size=self.upload_service.last_upload_size,
            uploaded_by=user_id,
        )

        document = self.repository.create(document)
        DocumentProcessor(self.repository, self.upload_service).process(document.id)
        return self.repository.get(document.id)
