import re

def generate_summary(cleaned_text: str, keywords: list[dict], num_sentences: int = 3) -> str:
    """
    Generates an extractive summary by scoring sentences based on top keyword occurrences.
    """
    if not cleaned_text:
        return ""

    # 1. Split text into individual sentences
    sentences = re.split(r'(?<=[.!?])\s+', cleaned_text)
    if len(sentences) <= num_sentences:
        return cleaned_text

    # 2. Create a lookup dictionary of keyword weights: {"government": 12, ...}
    keyword_weights = {item["keyword"]: item.get("score", 1.0) for item in keywords}

    # 3. Score each sentence based on the keywords it contains
    scored_sentences = []
    for index, sentence in enumerate(sentences):
        words = re.findall(r'\b[a-zA-Z]{3,}\b', sentence.lower())
        # Ignore overly short fragments (like page headers)
        if len(words) < 5:
            continue
        
        score = sum(keyword_weights.get(word, 0) for word in words)
        # Normalize slightly by sentence length so massive run-on sentences don't dominate
        normalized_score = score / len(words)
        scored_sentences.append((normalized_score, index, sentence))

    # 4. Pick the top N highest-scoring sentences
    top_sentences = sorted(scored_sentences, key=lambda x: x[0], reverse=True)[:num_sentences]

    # 5. Sort them back into their original reading order
    top_sentences_ordered = sorted(top_sentences, key=lambda x: x[1])

    return " ".join(sentence for _, _, sentence in top_sentences_ordered)