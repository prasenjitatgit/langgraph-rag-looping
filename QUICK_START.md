# Quick Start - 5 Minute Setup

Get langgraph-rag-looping running on your local machine in 5 minutes!

## Prerequisites

- Python 3.9+ installed
- Groq API key (get it free at https://console.groq.com/)

## Step-by-Step

### 1. Navigate to Project
```bash
cd langgraph-rag-looping
```

### 2. Create and Activate Virtual Environment
```bash
# Create virtual environment
python -m venv .venv

# Activate it
source .venv/bin/activate  # macOS/Linux
# OR
.venv\Scripts\activate      # Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment
```bash
# Create .env file
cat > .env << EOF
GROQ_API_KEY=your_groq_api_key_here
LLM_MODEL=llama-3.3-70b-versatile
LLM_TEMPERATURE=0.7
CHROMA_PERSIST_DIR=./chroma_db
CHROMA_COLLECTION_NAME=rag_collection
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
EOF
```

**Important**: Replace `your_groq_api_key_here` with your actual Groq API key!

### 5. Setup Knowledge Base
```bash
python setup_knowledge_base.py
```

### 6. Run the Application
```bash
python example_langgraph.py
```

## That's It! 🎉

Enter a query when prompted, for example:
- "What is machine learning?"
- "How does RAG work?"
- "Explain vector databases"

## Troubleshooting

**"Module not found"**: Make sure virtual environment is activated
```bash
source .venv/bin/activate
pip install -r requirements.txt
```

**"GROQ_API_KEY not found"**: Check your `.env` file exists and has the correct key

**"No documents found"**: Run `python setup_knowledge_base.py` first

## Next Steps

- Read [SETUP_GUIDE.md](SETUP_GUIDE.md) for detailed instructions
- Check [README.md](README.md) for architecture details
- See [QUICKSTART_LANGGRAPH.md](QUICKSTART_LANGGRAPH.md) for workflow info



