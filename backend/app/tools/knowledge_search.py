import json
import re
from pathlib import Path


DOCUMENTS_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "documents.json"
)

STOP_WORDS = {
    "the", "a", "an", "to", "of", "and", "in", "for",
    "is", "are", "how", "what", "can", "does", "do",
    "sri", "lanka", "lankan", "research", "relevant",
}


def tokenize(text: str) -> set[str]:
    words = set(re.findall(r"[a-z0-9]+", text.lower()))
    return words - STOP_WORDS


def search_knowledge_base(
    query: str,
    top_k: int = 3,
) -> list[dict[str, str]]:
    if not query.strip() or top_k < 1:
        return []

    documents = json.loads(
        DOCUMENTS_FILE.read_text(encoding="utf-8")
    )

    task_focus, _, question = query.lower().partition(" relevant to:")

    topics = {
        "industry", "licensing", "export", "compliance"
    }

    topic = next(
        (item for item in topics if item in tokenize(task_focus)),
        None,
    )

    if topic is None:
        return []

    query_words = tokenize(question or task_focus)
    candidates = []

    for document in documents:
        if document["topic"] != topic:
            continue

        overlap = len(query_words & tokenize(document["text"]))

        if overlap > 0:
            candidates.append((overlap, document))

    candidates.sort(key=lambda item: item[0], reverse=True)

    results = []

    for score, document in candidates[:top_k]:
        source = document["title"]
        page = document.get("page_number")

        if page is not None:
            source += f", page {page}"

        source += f" — {document['source']}"

        results.append({
            "text": document["text"],
            "source": source,
        })

    return results