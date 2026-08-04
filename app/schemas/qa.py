from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1)
    session_id: str = "default"
    top_k: int = Field(default=4, ge=1, le=10)


class Citation(BaseModel):
    source_name: str
    chunk_index: int
    document_id: str


class AnswerResponse(BaseModel):
    answer: str
    citations: list[Citation]
