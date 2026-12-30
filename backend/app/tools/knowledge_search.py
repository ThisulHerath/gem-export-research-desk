import json
from pathlib import Path


DOCUMENTS_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "documents.json"
)


def load_documents() -> list[dict[str, str]]:
    return json.loads(
        DOCUMENTS_FILE.read_text(encoding="utf-8")
    )


def search_knowledge_base(query: str) -> list[dict[str, str]]:
    task_focus = query.lower().strip().split(" relevant to:", 1)[0]

    documents = load_documents()

    return [
        {
            "text": document["text"],
            "source": document["source"],
        }
        for document in documents
        if document["topic"] in task_focus
    ]