# Local Setup Guide

Complete step-by-step guide to run the langgraph-rag-looping project on your local machine.

## Prerequisites

Before you begin, ensure you have:

1. **Python 3.9 or higher** installed
   - Check: `python --version` or `python3 --version`
   - Download: https://www.python.org/downloads/

2. **Groq API Key**
   - Sign up at: https://console.groq.com/
   - Get your API key from the dashboard

3. **Git** (optional, if cloning from repository)

---

## Step 1: Clone or Navigate to Project

If you have the project in a repository:
```bash
git clone <repository-url>
cd langgraph-rag-looping
```

Or if you already have the project locally:
```bash
cd /path/to/langgraph-rag-looping
```

---

## Step 2: Create Virtual Environment

Create a virtual environment to isolate dependencies:

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On macOS/Linux:
source .venv/bin/activate

# On Windows:
.venv\Scripts\activate
```

You should see `(.venv)` in your terminal prompt when activated.

---

## Step 3: Install Dependencies

Install all required packages:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This will install:
- MCP libraries
- Groq SDK
- ChromaDB
- LangGraph and LangChain
- Sentence transformers
- Other dependencies

**Expected time**: 2-5 minutes depending on your internet speed.

---

## Step 4: Configure Environment Variables

Create a `.env` file in the project root:

```bash
# Copy the example file
cp config.example.env .env
```

Or create `.env` manually and add:

```env
# LLM Configuration (Groq)
GROQ_API_KEY=your_groq_api_key_here
LLM_MODEL=llama-3.3-70b-versatile
LLM_TEMPERATURE=0.7

# MCP Server Configuration
MCP_SERVER_HOST=localhost
MCP_SERVER_PORT=8000

# ChromaDB Configuration
CHROMA_PERSIST_DIR=./chroma_db
CHROMA_COLLECTION_NAME=rag_collection

# Embedding Model
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

**Important**: Replace `your_groq_api_key_here` with your actual Groq API key!

---

## Step 5: Verify Installation

Test that everything is installed correctly:

```bash
# Check Python version
python --version

# Check if packages are installed
python -c "import groq; import chromadb; import langgraph; print('All packages installed!')"
```

---

## Step 6: Add Documents to Knowledge Base (First Time Setup)

Before running queries, you need to populate the ChromaDB knowledge base:

### Option A: Using Python Script

Create a file `setup_knowledge_base.py`:

```python
from mcp_server.rag.chroma_client import ChromaRAGClient

# Initialize client
rag_client = ChromaRAGClient()

# Add sample documents
documents = [
    "Machine learning is a subset of artificial intelligence that focuses on algorithms.",
    "Deep learning uses neural networks with multiple layers to learn complex patterns.",
    "Natural language processing enables computers to understand and generate human language.",
    "Vector databases store embeddings for efficient similarity search.",
    "RAG (Retrieval-Augmented Generation) combines retrieval and generation for better answers.",
    "LangGraph is a library for building stateful, multi-actor applications with LLMs.",
    "ChromaDB is an open-source vector database designed for AI applications.",
    "Groq provides fast inference for large language models using specialized hardware."
]

rag_client.add_documents(
    documents=documents,
    metadatas=[
        {"topic": "ml", "type": "definition"},
        {"topic": "dl", "type": "definition"},
        {"topic": "nlp", "type": "definition"},
        {"topic": "databases", "type": "definition"},
        {"topic": "rag", "type": "definition"},
        {"topic": "langgraph", "type": "definition"},
        {"topic": "chromadb", "type": "definition"},
        {"topic": "groq", "type": "definition"}
    ]
)

print(f"✓ Added {len(documents)} documents to the knowledge base!")
```

Run it:
```bash
python setup_knowledge_base.py
```

### Option B: Using Example Script

The example scripts will add documents automatically on first run.

---

## Step 7: Run the Application

You have several options to run the code:

### Option A: Traditional MCP Client

```bash
python -m mcp_client.client
```

This will:
1. Connect to MCP server
2. Prompt you for a query
3. Retrieve context from RAG
4. Generate response using Groq

### Option B: LangGraph Workflow (Recommended)

```bash
python example_langgraph.py
```

This uses the LangGraph workflow with better state management.

### Option C: Traditional Example

```bash
python example_usage.py
```

### Option D: Run MCP Server Separately

In one terminal:
```bash
python -m mcp_server.server
```

In another terminal, use the client to connect to it.

---

## Step 8: Test with a Query

When prompted, enter a query like:
- "What is machine learning?"
- "How does RAG work?"
- "Explain vector databases"

You should see:
1. Documents being retrieved
2. Context being formatted
3. LLM generating a response
4. Final answer displayed

---

## Troubleshooting

### Issue: "Module not found" errors

**Solution**: Make sure virtual environment is activated and dependencies are installed:
```bash
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### Issue: "GROQ_API_KEY not found"

**Solution**: 
1. Check that `.env` file exists in project root
2. Verify `GROQ_API_KEY` is set correctly
3. Make sure you're using `GROQ_API_KEY` not `OPENAI_API_KEY`

### Issue: "ChromaDB connection error"

**Solution**: 
- The `chroma_db` directory will be created automatically
- Make sure you have write permissions in the project directory

### Issue: "Model not found" error

**Solution**: 
- Verify the model name is correct: `llama-3.3-70b-versatile`
- Check Groq API status: https://status.groq.com/
- Ensure your API key has access to the model

### Issue: Import errors

**Solution**: 
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt

# Check Python path
python -c "import sys; print(sys.path)"
```

---

## Project Structure

After setup, your project should look like:

```
langgraph-rag-looping/
├── .venv/              # Virtual environment (created)
├── chroma_db/          # ChromaDB data (created automatically)
├── .env                # Your environment variables (create this)
├── mcp_client/         # Client code
├── mcp_server/         # Server code
├── src/                # Source code
├── requirements.txt    # Dependencies
└── ...
```

---

## Quick Start Commands Summary

```bash
# 1. Setup
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. Configure
cp config.example.env .env
# Edit .env and add your GROQ_API_KEY

# 3. Add documents (first time)
python setup_knowledge_base.py

# 4. Run
python example_langgraph.py
```

---

## Next Steps

1. **Add your own documents**: Modify `setup_knowledge_base.py` with your data
2. **Customize prompts**: Edit `src/rag/prompt_templates.py`
3. **Extend workflow**: Modify `src/workflows/rag_workflow.py`
4. **Read documentation**: Check `README.md` and `QUICKSTART_LANGGRAPH.md`

---

## Getting Help

- Check the main `README.md` for architecture details
- See `QUICKSTART_LANGGRAPH.md` for LangGraph-specific guide
- Review `MCP_CLIENT_EXPLANATION.md` for client code details
- Check Groq documentation: https://console.groq.com/docs

---

## Verification Checklist

Before running queries, verify:

- [ ] Python 3.9+ installed
- [ ] Virtual environment created and activated
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file created with `GROQ_API_KEY`
- [ ] Knowledge base populated with documents
- [ ] No import errors when running Python scripts

Once all checked, you're ready to use the RAG system!



