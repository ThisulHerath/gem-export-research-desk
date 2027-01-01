import json
from datetime import datetime, timezone
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader


DATA_DIR = Path(__file__).resolve().parent / "data"
RAW_DIR = DATA_DIR / "raw"

CHUNK_SIZE = 1000
OVERLAP = 150


def extract_html(url: str) -> list[tuple[int | None, str]]:
    response = requests.get(
        url,
        timeout=30,
        headers={"User-Agent": "GemExportResearchDesk/0.1"},
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.content, "html.parser")

    # Remove navigation and other content unrelated to the page.
    for tag in soup.select(
        "script, style, nav, header, footer, noscript, "
        "[role='navigation'], .site-header, .site-footer, "
        ".elementor-location-header, .elementor-location-footer, "
        ".menu, .sub-menu"
    ):
        if tag.parent is not None:
            tag.decompose()

    content = (
        soup.select_one(".entry-content")
        or soup.find("main")
        or soup.find("article")
        or soup.body
        or soup
    )

    text = content.get_text(separator=" ", strip=True)
    text = " ".join(text.split())

    return [(None, text)]


def read_pages(source: dict) -> list[tuple[int | None, str]]:
    source_type = source.get("type", "").lower()

    if source_type == "html":
        return extract_html(source["source"])

    path = RAW_DIR / source["file"]
    extension = path.suffix.lower()

    if extension == ".pdf":
        reader = PdfReader(path)

        return [
            (number, page.extract_text() or "")
            for number, page in enumerate(reader.pages, start=1)
        ]

    if extension == ".txt":
        return [(None, path.read_text(encoding="utf-8"))]

    raise ValueError(f"Unsupported source: {path.name}")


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
    sources_file = DATA_DIR / "sources.json"

    sources = json.loads(
        sources_file.read_text(encoding="utf-8")
    )

    documents = []
    retrieved_at = datetime.now(timezone.utc).isoformat()

    for source in sources:
        count_before = len(documents)

        pages = read_pages(source)

        for page_number, text in pages:
            chunks = chunk_text(text)

            for index, chunk in enumerate(chunks):
                documents.append({
                    "id": f"{source['id']}:{page_number}:{index}",
                    "topic": source["topic"],
                    "title": source["title"],
                    "text": chunk,
                    "source": source["source"],
                    "source_type": source.get(
                        "type",
                        Path(source.get("file", "")).suffix.lstrip("."),
                    ),
                    "page_number": page_number,
                    "retrieved_at": retrieved_at,
                })

        count = len(documents) - count_before

        print(f"{source['id']}: {count} chunks")

    if not documents:
        raise ValueError("No text was extracted.")

    output = DATA_DIR / "documents.json"

    output.write_text(
        json.dumps(
            documents,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print(f"\nSaved {len(documents)} chunks to {output}")


if __name__ == "__main__":
    main()