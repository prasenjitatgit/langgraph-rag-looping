# Interactive RAG Testing Guide

This guide shows you how to test the RAG application interactively from the console.

## Quick Start

### Option 1: Full Interactive Console (Recommended)

```bash
# Activate virtual environment
source .venv/bin/activate

# Run interactive console
python3 interactive_rag.py
```

**Features:**
- Interactive question-answer loop
- Commands: `/help`, `/context`, `/stats`, `/quit`
- Shows retrieved documents
- Verbose mode with `/verbose` or `/v`

### Option 2: Simple Interactive Console

```bash
# Activate virtual environment
source .venv/bin/activate

# Run simple interactive console
python3 interactive_simple.py
```

**Features:**
- Simple question-answer loop
- Type `quit` to exit
- Minimal interface

## Usage Examples

### Starting the Interactive Console

```bash
$ source .venv/bin/activate
$ python3 interactive_rag.py

🚀 Initializing RAG System...
------------------------------------------------------------
✓ ChromaDB connected
✓ LangGraph workflow initialized
✓ Groq LLM ready (llama-3.3-70b-versatile)
------------------------------------------------------------

============================================================
🤖 Interactive RAG Console
============================================================

Type your questions or /help for commands
Press Ctrl+C or type /quit to exit

🤔 You: 
```

### Asking Questions

```
🤔 You: What is machine learning?

============================================================
🔍 Query: What is machine learning?
============================================================
⏳ Processing...

------------------------------------------------------------
📚 Retrieved Documents:
------------------------------------------------------------
  Found 3 relevant document(s)

------------------------------------------------------------
💬 Response:
------------------------------------------------------------

Machine learning is a subset of artificial intelligence that 
focuses on algorithms and statistical models to enable systems 
to learn from data...

🤔 You: 
```

### Using Commands

```
🤔 You: /help

============================================================
Available Commands:
============================================================
  /help, /h          - Show this help message
  /context, /c       - Show retrieved context for last query
  /stats, /s         - Show knowledge base statistics
  /clear             - Clear the screen
  /quit, /q, /exit   - Exit the application
============================================================

Just type your question to get an answer!

🤔 You: /context

📄 Last Retrieved Context:
------------------------------------------------------------

[1] Machine learning is a subset of artificial intelligence...
    Metadata: {'topic': 'ml', 'type': 'definition'}

[2] Deep learning uses neural networks...
    Metadata: {'topic': 'dl', 'type': 'definition'}

🤔 You: /stats

📊 Knowledge Base Status:
  ✓ Knowledge base has documents
  ✓ Sample query returned 1 result(s)

🤔 You: /quit

👋 Goodbye!
```

## Available Commands

### `/help` or `/h`
Show help information with all available commands.

### `/context` or `/c`
Display the retrieved context from the last query. Useful for debugging and understanding what documents were used.

### `/stats` or `/s`
Show knowledge base statistics and status.

### `/verbose` or `/v`
Show retrieved context along with the response for the current query.

Example:
```
🤔 You: /verbose What is RAG?

[Shows context + response]
```

### `/clear`
Clear the terminal screen.

### `/quit`, `/q`, or `/exit`
Exit the interactive console.

## Testing Workflow

### 1. Start the Console
```bash
source .venv/bin/activate
python3 interactive_rag.py
```

### 2. Test Basic Queries
```
🤔 You: What is machine learning?
🤔 You: How does RAG work?
🤔 You: Explain vector databases
```

### 3. Check Retrieved Context
```
🤔 You: /context
```

### 4. Test with Verbose Mode
```
🤔 You: /verbose What is LangGraph?
```

### 5. Check Knowledge Base
```
🤔 You: /stats
```

### 6. Exit
```
🤔 You: /quit
```

## Tips for Testing

### 1. Test Different Query Types
- **Factual questions**: "What is X?"
- **How questions**: "How does X work?"
- **Comparison**: "What's the difference between X and Y?"
- **Complex queries**: Multi-part questions

### 2. Check Context Quality
Use `/context` or `/verbose` to see what documents were retrieved. This helps you:
- Understand why certain answers were given
- Identify if relevant documents are being found
- Debug retrieval issues

### 3. Test Edge Cases
- Very short queries: "ML?"
- Very long queries: Detailed questions
- Queries with no matches: "What is XYZ?" (if XYZ isn't in knowledge base)
- Multiple questions in one: "What is ML and how does it work?"

### 4. Monitor Performance
- Note response time
- Check if retrieved documents are relevant
- Verify answer quality

## Troubleshooting

### Issue: "No documents found"
**Solution**: Make sure knowledge base is populated:
```bash
python3 setup_knowledge_base.py
```

### Issue: "API key error"
**Solution**: Check your Groq API key:
```bash
python3 check_groq_key.py
```

### Issue: "Module not found"
**Solution**: Activate virtual environment:
```bash
source .venv/bin/activate
```

## Example Session

```
$ python3 interactive_rag.py

🚀 Initializing RAG System...
✓ ChromaDB connected
✓ LangGraph workflow initialized
✓ Groq LLM ready

🤔 You: What is machine learning?

🔍 Query: What is machine learning?
⏳ Processing...

📚 Retrieved Documents: Found 2 relevant document(s)

💬 Response:
Machine learning is a subset of artificial intelligence that 
focuses on algorithms and statistical models...

🤔 You: /context

📄 Last Retrieved Context:
[1] Machine learning is a subset of artificial intelligence...
[2] Deep learning uses neural networks...

🤔 You: How does RAG work?

🔍 Query: How does RAG work?
...

🤔 You: /quit
👋 Goodbye!
```

## Advanced: Custom Testing Script

You can also create your own test script:

```python
import asyncio
from mcp_client.client_with_langgraph import MCPClientLangGraphDirect
from mcp_server.rag.chroma_client import ChromaRAGClient

async def test_queries():
    rag_client = ChromaRAGClient()
    client = MCPClientLangGraphDirect(rag_client=rag_client)
    
    queries = [
        "What is machine learning?",
        "How does RAG work?",
        "Explain vector databases"
    ]
    
    for query in queries:
        print(f"\nQuery: {query}")
        result = await client.process_query(query)
        print(f"Response: {result['response']}\n")

asyncio.run(test_queries())
```

## Next Steps

- Test with your own documents
- Modify prompts in `src/rag/prompt_templates.py`
- Customize workflow in `src/workflows/rag_workflow.py`
- Add more documents to knowledge base

Happy testing! 🚀



