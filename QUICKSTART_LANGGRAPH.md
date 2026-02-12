# LangGraph RAG Workflow - Quick Start Guide

This guide will help you get started with the LangGraph RAG workflow implementation.

## What is LangGraph?

LangGraph is a library for building stateful, multi-actor applications with LLMs. It allows you to create workflows where each step maintains and updates state, making it easier to build complex, multi-step LLM applications.

## RAG Workflow Architecture

The RAG workflow consists of 4 nodes connected in a linear pipeline:

```
┌─────────────┐
│ User Query │
└─────┬───────┘
      │
      ▼
┌─────────────────┐
│ Retrieve Node   │ → Queries ChromaDB for relevant documents
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Format Context  │ → Formats documents into readable text
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Create Prompt   │ → Combines query + context into prompt
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Generate        │ → Invokes LLM to generate response
│ Response        │
└────────┬────────┘
         │
         ▼
┌─────────────┐
│   Response  │
└─────────────┘
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Environment

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_api_key_here
LLM_MODEL=llama-3.3-70b-versatile
CHROMA_PERSIST_DIR=./chroma_db
CHROMA_COLLECTION_NAME=rag_collection
```

### 3. Add Documents to Knowledge Base

```python
from mcp_server.rag.chroma_client import ChromaRAGClient

rag_client = ChromaRAGClient()
rag_client.add_documents(
    documents=[
        "Machine learning is a subset of AI.",
        "Python is a programming language.",
    ],
    metadatas=[
        {"topic": "ai"},
        {"topic": "programming"}
    ]
)
```

### 4. Run the Workflow

```python
import asyncio
from mcp_client.client_with_langgraph import MCPClientLangGraphDirect
from mcp_server.rag.chroma_client import ChromaRAGClient

async def main():
    # Initialize
    rag_client = ChromaRAGClient()
    client = MCPClientLangGraphDirect(rag_client=rag_client)
    
    # Process query
    result = await client.process_query("What is machine learning?")
    
    # Access results
    print(f"Response: {result['response']}")
    print(f"Retrieved {len(result['retrieved_context'])} documents")
    print(f"Formatted context: {result['formatted_context']}")

asyncio.run(main())
```

Or use the example:

```bash
python example_langgraph.py
```

## Workflow State

The workflow maintains state throughout execution. The state includes:

- `query`: Original user query
- `retrieved_context`: List of documents from ChromaDB
- `formatted_context`: Formatted text of retrieved documents
- `prompt`: Final prompt sent to LLM
- `response`: LLM-generated response
- `messages`: Conversation history

## Advantages of LangGraph

1. **State Management**: All intermediate results are preserved in state
2. **Debugging**: Easy to inspect state at each step
3. **Extensibility**: Add new nodes or conditional logic easily
4. **Monitoring**: Track workflow execution and performance
5. **Error Handling**: Built-in error handling and recovery

## Customizing the Workflow

You can customize the workflow by modifying `src/workflows/rag_workflow.py`:

```python
# Add a new node
def my_custom_node(self, state: RAGState) -> RAGState:
    # Your custom logic
    return {**state, "custom_field": "value"}

# Add to graph
workflow.add_node("custom", self.my_custom_node)
workflow.add_edge("create_prompt", "custom")
workflow.add_edge("custom", "generate_response")
```

## Synchronous vs Asynchronous

The workflow supports both sync and async execution:

```python
# Async (recommended)
result = await client.process_query(query)

# Sync
result = client.process_query_sync(query)
```

## Next Steps

- Explore the workflow state at each step
- Add conditional logic based on retrieval quality
- Implement multi-turn conversations
- Add feedback loops for improving retrieval

For more details, see the main [README.md](README.md).

