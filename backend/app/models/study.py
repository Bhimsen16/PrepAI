from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.core.database import Base

class StudyDocument(Base):
    __tablename__ = "study_documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    summary = Column(Text, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationship to flashcards
    flashcards = relationship("Flashcard", back_populates="document", cascade="all, delete-orphan")


class Flashcard(Base):
    __tablename__ = "flashcards"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("study_documents.id"), nullable=False)
    front = Column(Text, nullable=False)
    back = Column(String(255), nullable=False)
    context_keyword = Column(String(100), nullable=False)

    document = relationship("StudyDocument", back_populates="flashcards")