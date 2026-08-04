import uuid
from io import BytesIO
from pathlib import Path
from fastapi import UploadFile
from app.core.config import settings
from app.rag.parser import UnsupportedDocumentType
from app.storage.minio_client import client

class UploadService:
    allowed_extensions = {".pdf", ".docx", ".pptx", ".csv"}

    def __init__(self):
        self.bucket_name = settings.minio_bucket
        self.last_upload_size = 0

    def upload(self, file: UploadFile):

        extension = Path(file.filename).suffix.lower()
        if extension not in self.allowed_extensions:
            allowed = ", ".join(sorted(self.allowed_extensions))
            raise UnsupportedDocumentType(
                f"Unsupported file type. Allowed types: {allowed}"
            )

        object_name = (
            f"{uuid.uuid4()}{extension}"
        )

        data = file.file.read()
        self.last_upload_size = len(data)

        client.put_object(
            bucket_name=self.bucket_name,
            object_name=object_name,
            data=BytesIO(data),
            length=len(data),
            content_type=file.content_type,
        )

        return object_name

    def download(self, object_name: str) -> bytes:
        response = client.get_object(
            bucket_name=self.bucket_name,
            object_name=object_name,
        )
        try:
            return response.read()
        finally:
            response.close()
