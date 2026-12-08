from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import StudyDocument, Flashcard
from app.schemas.study import UploadResponse, DocumentSummaryOut, DocumentDetailOut
from app.services.pdf_service import extract_text_from_pdf
from app.services.text_cleaner import clean_pdf_text
from app.services.keyword_extractor import extract_keywords
from app.services.summarizer import generate_summary
from app.services.flashcard_generator import generate_flashcards
from app.services.quiz_generator import generate_mcqs

router = APIRouter()

@router.post("/upload-pdf", response_model=UploadResponse)
async def upload_pdf(file: UploadFile = File(...), db: Session = Depends(get_db)):
    # Validate file type
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    
    # Read file contents into memory
    contents = await file.read()
    
    # Extract raw text grom pdf
    raw_text = extract_text_from_pdf(contents)
    
    if not raw_text.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from PDF. File might be empty or image-based.")

    # Clean the raw text
    cleaned_text = clean_pdf_text(raw_text)

    # Extract top 10 study keywords
    keywords = extract_keywords(cleaned_text, top_n=10)

    # Generate extractive summary
    summary = generate_summary(cleaned_text, keywords, num_sentences=3)

    # Generate active-recall flashcards
    flashcards = generate_flashcards(cleaned_text, keywords, max_cards=5)

    # Generate mcqs
    mcqs = generate_mcqs(cleaned_text, keywords, max_questions=5)

    # 1. Save parent document record
    db_doc = StudyDocument(filename=file.filename, summary=summary)
    db.add(db_doc)
    db.commit()
    db.refresh(db_doc)

    # 2. Save associated flashcards
    for card in flashcards:
        db_card = Flashcard(
            document_id=db_doc.id,
            front=card["front"],
            back=card["back"],
            context_keyword=card["context_keyword"]
        )
        db.add(db_card)
    db.commit()

    return {
        "document_id": db_doc.id,
        "filename": db_doc.filename,
        "summary": db_doc.summary,
        "top_keywords": keywords,
        "flashcards": flashcards,
        "mcqs": mcqs,
    }

@router.get("/documents", response_model=list[DocumentSummaryOut])
def list_documents(db: Session = Depends(get_db)):
    """Returns all saved Loksewa study documents."""
    docs = db.query(StudyDocument).order_by(StudyDocument.created_at.desc()).all()
    return [
        {
            "id": doc.id,
            "filename": doc.filename,
            "summary": doc.summary,
            "flashcard_count": len(doc.flashcards),
            "created_at": doc.created_at
        }
        for doc in docs
    ]

@router.get("/documents/{document_id}/flashcards", response_model=DocumentDetailOut)
def get_document_flashcards(document_id: int, db: Session = Depends(get_db)):
    """Retrieves all flashcards for a specific saved document."""
    doc = db.query(StudyDocument).filter(StudyDocument.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Study document not found.")

    return {
        "document_id": doc.id,
        "filename": doc.filename,
        "summary": doc.summary,
        "flashcards": doc.flashcards,
    }

@router.delete("/documents/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db)):
    """Deletes a study document and all its associated flashcards."""
    doc = db.query(StudyDocument).filter(StudyDocument.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Study document not found.")
    
    db.delete(doc)
    db.commit()
    return {"message": f"Document '{doc.filename}' and its flashcards were deleted."}