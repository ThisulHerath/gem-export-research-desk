import json
from pathlib import Path

from pypdf import PdfReader


DATA_DIR = Path(__file__).resolve().parent / "data"
RAW_DIR = DATA_DIR / "raw"
CHUNK_SIZE = 1000
OVERLAP = 150


def read_pages(path: Path) -> list[tuple[int | None, str]]:
    if path.suffix.lower() == ".pdf":
        reader = PdfReader(path)
        return [
            (number, page.extract_text() or "")
            for number, page in enumerate(reader.pages, start=1)
        ]

    if path.suffix.lower() == ".txt":
        return [(None, path.read_text(encoding="utf-8"))]

    raise ValueError(f"Unsupported file type: {path.suffix}")


def chunk_text(text: str) -> list[str]:
    text = " ".join(text.split())
    chunks = []
    start = 0

    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))
        chunks.append(text[start:end])

        if end == len(text):
            break

        start = end - OVERLAP

    return chunks


def main():
    sources = json.loads(
        (DATA_DIR / "sources.json").read_text(encoding="utf-8")
    )
    documents = []

    for source in sources:
        path = RAW_DIR / source["file"]

        for page_number, text in read_pages(path):
            for index, chunk in enumerate(chunk_text(text)):
                documents.append({
                    "id": f"{source['id']}:{page_number}:{index}",
                    "topic": source["topic"],
                    "title": source["title"],
                    "text": chunk,
                    "source": source["source"],
                    "page_number": page_number,
                })

    if not documents:
        raise ValueError("No text was extracted from the documents.")

    output = DATA_DIR / "documents.json"
    output.write_text(
        json.dumps(documents, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Saved {len(documents)} chunks to {output}")


if __name__ == "__main__":
    main()