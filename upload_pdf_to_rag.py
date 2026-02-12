"""Upload text extracted from a PDF into the RAG collection."""

import argparse
import sys
from pathlib import Path

from pypdf import PdfReader

from src.rag.chroma_client import ChromaRAGClient


def extract_text_from_pdf(pdf_path: str) -> list[tuple[str, int]]:
    """Extract text per page. Returns list of (text, page_number)."""
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")
    if path.suffix.lower() != ".pdf":
        raise ValueError(f"Not a PDF file: {pdf_path}")
    reader = PdfReader(str(path))
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = text.strip()
        if text:
            pages.append((text, i))
    return pages


def chunk_text(text: str, max_chars: int = 800, overlap: int = 100) -> list[str]:
    """Split long text into overlapping chunks for better retrieval."""
    if len(text) <= max_chars:
        return [text] if text.strip() else []
    chunks = []
    start = 0
    while start < len(text):
        end = start + max_chars
        chunk = text[start:end]
        # Prefer breaking at paragraph or sentence
        if end < len(text):
            for sep in ["\n\n", "\n", ". "]:
                last = chunk.rfind(sep)
                if last > max_chars // 2:
                    chunk = chunk[: last + len(sep)]
                    end = start + len(chunk)
                    break
        chunks.append(chunk.strip())
        start = end - overlap if end < len(text) else len(text)
    return [c for c in chunks if c]


def upload_pdf(
    pdf_path: str,
    collection_name: str | None = None,
    chunk_by_page: bool = True,
    max_chunk_chars: int = 800,
) -> int:
    """
    Upload PDF content to the RAG collection.
    If chunk_by_page is True, each page is one document; else pages are split into max_chunk_chars chunks.
    Returns number of documents added.
    """
    pages = extract_text_from_pdf(pdf_path)
    if not pages:
        print("No text extracted from PDF.")
        return 0
    documents = []
    metadatas = []
    base_name = Path(pdf_path).stem
    for text, page_no in pages:
        if chunk_by_page or len(text) <= max_chunk_chars:
            documents.append(text)
            metadatas.append({"source": base_name, "page": page_no})
        else:
            chunks = chunk_text(text, max_chars=max_chunk_chars)
            for i, ch in enumerate(chunks):
                documents.append(ch)
                metadatas.append({"source": base_name, "page": page_no, "chunk": i + 1})
    client = ChromaRAGClient(collection_name=collection_name or "rag_collection")
    client.add_documents(documents=documents, metadatas=metadatas)
    return len(documents)


def main():
    parser = argparse.ArgumentParser(description="Upload a PDF into the RAG collection.")
    parser.add_argument("pdf_path", help="Path to the PDF file")
    parser.add_argument(
        "--no-page-chunks",
        action="store_true",
        help="Split long pages into smaller chunks (default: one doc per page)",
    )
    parser.add_argument(
        "--max-chars",
        type=int,
        default=800,
        help="Max characters per chunk when not using page chunks (default: 800)",
    )
    parser.add_argument(
        "--collection",
        default="rag_collection",
        help="ChromaDB collection name (default: rag_collection)",
    )
    args = parser.parse_args()
    try:
        n = upload_pdf(
            args.pdf_path,
            collection_name=args.collection,
            chunk_by_page=not args.no_page_chunks,
            max_chunk_chars=args.max_chars,
        )
        print(f"Uploaded {n} document(s) from {args.pdf_path} to '{args.collection}'.")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
