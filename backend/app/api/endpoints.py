from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.pdf_service import extract_text_from_pdf
from app.services.text_cleaner import clean_pdf_text
from app.services.keyword_extractor import extract_keywords

router = APIRouter()

@router.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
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

    return {
        "filename": file.filename,
        "raw_character_count": len(raw_text),
        "cleaned_character_count": len(cleaned_text),
        "top_keywords": keywords,
        "preview": cleaned_text[:500] + "...",  # First 500 characters
        "full_cleaned_text": cleaned_text,
    }