from pydantic import BaseModel, ConfigDict
from datetime import datetime

class KeywordItem(BaseModel):
    keyword: str
    score: float

class FlashcardOut(BaseModel):
    id: int | None = None
    front: str
    back: str
    context_keyword: str

    model_config = ConfigDict(from_attributes=True)

class MCQItem(BaseModel):
    question: str
    options: list[str]
    correct_answer: str
    context_keyword: str

class UploadResponse(BaseModel):
    document_id: int
    filename: str
    summary: str
    top_keywords: list[KeywordItem]
    flashcards: list[FlashcardOut]
    mcqs: list[MCQItem]

class DocumentSummaryOut(BaseModel):
    id: int
    filename: str
    summary: str
    flashcard_count: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class DocumentDetailOut(BaseModel):
    document_id: int
    filename: str
    summary: str
    flashcards: list[FlashcardOut]