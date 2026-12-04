import re
from collections import Counter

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
    Extracts top study terms and frequencies from cleaned text.
    Returns a list of dicts: [{"keyword": "government", "count": 12}]
    """
    if not cleaned_text:
        return []

    # Convert text to lowercase and extract words (3+ letters long)
    words = re.findall(r'\b[a-zA-Z]{3,}\b', cleaned_text.lower())

    # Filter out common stop words
    filtered_words = [word for word in words if word not in STOP_WORDS]

    # Count frequencies
    word_counts = Counter(filtered_words)

    # Format top N keywords
    top_keywords = [
        {"keyword": word, "count": count}
        for word, count in word_counts.most_common(top_n)
    ]

    return top_keywords