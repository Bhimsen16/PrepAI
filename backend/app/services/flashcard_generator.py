import re

def generate_flashcards(cleaned_text: str, keywords: list[dict], max_cards: int = 5) -> list[dict]:
    """
    Generates active-recall cloze flashcards by matching top keywords to context sentences.
    """
    if not cleaned_text or not keywords:
        return []

    sentences = re.split(r'(?<=[.!?])\s+', cleaned_text)
    flashcards = []
    used_sentences = set()

    for item in keywords:
        if len(flashcards) >= max_cards:
            break

        target_word = item["keyword"]
        # Case-insensitive whole-word match
        pattern = re.compile(rf'\b({re.escape(target_word)})\b', re.IGNORECASE)

        for sentence in sentences:
            if sentence in used_sentences or len(sentence.split()) < 6:
                continue

            if pattern.search(sentence):
                # Replace the keyword with a blank line for the question front
                # Strip leading bullet points or dashes before masking the keyword
                clean_sentence = sentence.lstrip("•-* ").strip()
                question_text = pattern.sub("________", clean_sentence, count=1)
                
                flashcards.append({
                    "front": f"Fill in the blank: {question_text}",
                    "back": target_word.capitalize(),
                    "context_keyword": target_word
                })
                used_sentences.add(sentence)
                break

    return flashcards