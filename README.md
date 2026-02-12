# langgraph-rag-looping

RAG (Retrieval-Augmented Generation) using ChromaDB and a LangGraph workflow with reflect-and-retry.

## Project Structure

```
langgraph-rag-looping/
├── src/
│   ├── rag/                  # RAG utilities
│   │   ├── chroma_client.py  # ChromaDB client
│   │   └── prompt_templates.py
│   ├── workflows/
│   │   └── rag_workflow.py   # LangGraph RAG pipeline (retrieve → format → prompt → generate → reflect)
│   └── utils/
├── static/                   # Web UI
│   └── index.html
├── tests/
├── api_server.py             # Flask API + web UI
├── interactive_rag.py        # Console interface
├── setup_knowledge_base.py   # Seed sample documents
├── upload_pdf_to_rag.py      # Ingest PDFs into RAG collection
├── delete_chroma_db.py       # Clear collection/database
├── inspect_chroma_db.py      # Inspect collection
├── check_groq_key.py        # Validate Groq API key
├── requirements.txt
└── README.md
```

## Quick Start

See [SETUP_GUIDE.md](SETUP_GUIDE.md) for full setup.

```bash
python -m venv .venv
source .venv/bin/activate   # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
cp config.example.env .env
# Edit .env: set GROQ_API_KEY
python setup_knowledge_base.py   # optional: seed docs
python interactive_rag.py        # console
# or
python api_server.py             # web UI at http://localhost:5000
```

## LangGraph Workflow

1. **retrieve** – ChromaDB similarity search
2. **format_context** – Format docs for the prompt
3. **create_prompt** – Query + context (and retry instruction when looping)
4. **generate_response** – Groq LLM
5. **reflect** – If response is insufficient (short or “not enough info”), loop back to create_prompt and generate again (max 2 attempts)

## Adding Documents

- **Sample docs:** `python setup_knowledge_base.py`
- **From PDF:** `python upload_pdf_to_rag.py /path/to/file.pdf`
- **Programmatic:** use `src.rag.chroma_client.ChromaRAGClient.add_documents()`

## Configuration

Copy `config.example.env` to `.env` and set:

- `GROQ_API_KEY` – required for LLM
- `CHROMA_PERSIST_DIR`, `CHROMA_COLLECTION_NAME` – ChromaDB
- `EMBEDDING_MODEL` – default `sentence-transformers/all-MiniLM-L6-v2`

## Dependencies

- `groq`, `chromadb`, `sentence-transformers`, `langgraph`, `langchain`, `langchain-groq`, `flask`, `python-dotenv`, `pypdf` (for PDF upload)

## License

MIT
