import re

def clean_pdf_text(raw_text: str) -> str:
    # Cleans raw text extracted from pypdf.

    if not raw_text:
        return ""

    # Fix words split across lines with hyphens (e.g., "Govern-\nment" -> "Government")
    text = re.sub(r'(\w+)-\n(\w+)', r'\1\2', raw_text)

    # Replace newlines and extra spaces with a single space
    text = re.sub(r'\s+', ' ', text)

    # Trim extra space at the beginning and end
    cleaned_text = text.strip()

    return cleaned_text