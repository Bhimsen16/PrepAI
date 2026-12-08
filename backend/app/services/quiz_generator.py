import re
import random

def generate_mcqs(cleaned_text: str, keywords: list[dict], max_questions: int = 5) -> list[dict]:
    """
    Generates Loksewa-style 4-option MCQs using top TF-IDF keywords as answers and distractors.
    """
    if not cleaned_text or len(keywords) < 4:
        return []

    sentences = re.split(r'(?<=[.!?])\s+', cleaned_text)
    all_terms = [item["keyword"].capitalize() for item in keywords]
    mcqs = []
    used_sentences = set()

    for item in keywords:
        if len(mcqs) >= max_questions:
            break

        target_word = item["keyword"]
        correct_answer = target_word.capitalize()
        pattern = re.compile(rf'\b({re.escape(target_word)})\b', re.IGNORECASE)

        for sentence in sentences:
            if sentence in used_sentences or len(sentence.split()) < 6:
                continue

            if pattern.search(sentence):
                clean_sentence = sentence.lstrip("•-* ").strip()
                question_text = pattern.sub("________", clean_sentence, count=1)

                # Pick 3 distinct distractors from other top keywords in the same document
                distractor_pool = [term for term in all_terms if term.lower() != target_word.lower()]
                if len(distractor_pool) < 3:
                    continue

                distractors = random.sample(distractor_pool, 3)
                options = distractors + [correct_answer]
                random.shuffle(options)

                mcqs.append({
                    "question": question_text,
                    "options": options,
                    "correct_answer": correct_answer,
                    "context_keyword": target_word
                })
                used_sentences.add(sentence)
                break

    return mcqs