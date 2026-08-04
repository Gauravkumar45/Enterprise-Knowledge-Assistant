from uuid import UUID
from typing import Optional
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.repositories.document_repository import DocumentRepository
from app.rag.exceptions import EmptyDocumentError, RagInferenceError
from app.rag.parser import UnsupportedDocumentType
from app.schemas.document import DocumentResponse
from app.schemas.qa import AnswerResponse, QuestionRequest
from app.services.document_service import DocumentService
from app.services.qa_service import QAService
from app.storage.upload_service import UploadService


router = APIRouter(prefix="/documents", tags=["Documents"])


def get_document_repository(db: Session = Depends(get_db)) -> DocumentRepository:
    return DocumentRepository(db)


@router.post(
    "/upload",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
def upload_document(
    user_id: Optional[UUID],
    file: UploadFile = File(...),
    repository: DocumentRepository = Depends(get_document_repository),
):
    service = DocumentService(repository, UploadService())

    try:
        return service.upload_document(file, user_id)
    except (UnsupportedDocumentType, EmptyDocumentError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except (RuntimeError, RagInferenceError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc


@router.post("/ask", response_model=AnswerResponse)
def ask_question(
    payload: QuestionRequest,
    repository: DocumentRepository = Depends(get_document_repository),
):
    service = QAService(repository)

    try:
        return service.ask(
            payload.question,
            session_id=payload.session_id,
            top_k=payload.top_k,
        )
    except (RuntimeError, RagInferenceError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
