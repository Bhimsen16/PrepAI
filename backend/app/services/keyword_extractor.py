import re
from sklearn.feature_extraction.text import TfidfVectorizer

# Standard stop words to ignore during keyword ranking
STOP_WORDS = {
    "a", "an", "the", "and", "or", "but", "if", "because", "as", "what",
    "when", "where", "how", "who", "which", "this", "that", "these", "those",
    "is", "are", "was", "were", "be", "been", "being", "have", "has", "had",
    "do", "does", "did", "to", "from", "in", "out", "on", "off", "over",
    "under", "again", "further", "then", "once", "here", "there", "all",
    "any", "both", "each", "few", "more", "most", "other", "some", "such",
    "no", "nor", "not", "only", "own", "same", "so", "than", "too", "very",
    "can", "will", "just", "should", "now", "of", "for", "with", "into",
    "like", "using", "used", "also", "based", "between", "through", "during",
    "pdf", "page", "slide", "notes", "chapter", "example"
}

def extract_keywords(cleaned_text: str, top_n: int = 10) -> list[dict]:
    """
    Extracts top domain-specific keywords using scikit-learn's TF-IDF across sentences.
    """
    if not cleaned_text or not cleaned_text.strip():
        return []

    # Split text into sentences to treat each sentence as a mini-document for IDF scoring
    sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', cleaned_text) if len(s.split()) >= 4]
    if not sentences:
        sentences = [cleaned_text]

    vectorizer = TfidfVectorizer(
        stop_words="english",
        token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z0-9-]{2,}\b",  # Keeps terms like TF-IDF, C#, IPv4
        max_features=100
    )

    try:
        tfidf_matrix = vectorizer.fit_transform(sentences)
    except ValueError:
        return []

    feature_names = vectorizer.get_feature_names_out()
    # Sum TF-IDF weights across all sentences to find the highest-value terms
    scores = tfidf_matrix.sum(axis=0).A1

    ranked = sorted(
        zip(feature_names, scores),
        key=lambda x: x[1],
        reverse=True
    )

    keywords = []
    for word, score in ranked:
        if word.lower() in STOP_WORDS:
            continue
        keywords.append({
            "keyword": word,
            "score": round(float(score), 4)
        })
        if len(keywords) >= top_n:
            break

    return keywords