# LangGraph Nodes in RAG Workflow

This document explains the LangGraph nodes in the RAG workflow.

## Workflow Overview

The RAG workflow consists of **4 nodes** connected in a linear pipeline:

```
User Query
    ↓
[retrieve] → [format_context] → [create_prompt] → [generate_response]
    ↓              ↓                  ↓                    ↓
Retrieved      Formatted          Final Prompt        LLM Response
Documents      Context
```

## Node Details

### 1. **retrieve** Node
**Function**: `retrieve_node()`

**Purpose**: Retrieves relevant documents from ChromaDB using the user's query.

**What it does**:
- Takes the user query from state
- Queries ChromaDB for similar documents (top 5 results)
- Updates state with retrieved documents

**Input State**:
```python
{
    "query": "What is machine learning?",
    "retrieved_context": [],
    ...
}
```

**Output State**:
```python
{
    "query": "What is machine learning?",
    "retrieved_context": [
        {"content": "...", "metadata": {...}, ...},
        {"content": "...", "metadata": {...}, ...},
        ...
    ],
    ...
}
```

**Code Location**: `src/workflows/rag_workflow.py` lines 71-87

---

### 2. **format_context** Node
**Function**: `format_context_node()`

**Purpose**: Formats the retrieved documents into a readable text string.

**What it does**:
- Takes retrieved documents from state
- Formats each document with numbering and metadata
- Creates a formatted string for use in prompts
- Handles empty results gracefully

**Input State**:
```python
{
    "retrieved_context": [
        {"content": "ML is...", "metadata": {"topic": "ml"}},
        ...
    ],
    ...
}
```

**Output State**:
```python
{
    "formatted_context": """
Document 1:
  Content: ML is...
  Metadata: {'topic': 'ml'}

Document 2:
  Content: ...
    """,
    ...
}
```

**Code Location**: `src/workflows/rag_workflow.py` lines 89-120

---

### 3. **create_prompt** Node
**Function**: `create_prompt_node()`

**Purpose**: Creates a complete prompt combining the query and formatted context.

**What it does**:
- Takes the user query and formatted context
- Combines them into a structured prompt
- Includes instructions for the LLM
- Updates state with the final prompt

**Input State**:
```python
{
    "query": "What is machine learning?",
    "formatted_context": "Document 1: ...",
    ...
}
```

**Output State**:
```python
{
    "prompt": """
You are a helpful assistant that answers questions based on the provided context.

Context from knowledge base:
Document 1: ...

User Query: What is machine learning?

Please provide a comprehensive answer...
    """,
    ...
}
```

**Code Location**: `src/workflows/rag_workflow.py` lines 122-147

---

### 4. **generate_response** Node
**Function**: `generate_response_node()`

**Purpose**: Invokes the LLM (Groq) to generate the final response.

**What it does**:
- Takes the prompt from state
- Creates LangChain messages (System + Human)
- Invokes Groq LLM (llama-3.3-70b-versatile)
- Extracts response text
- Updates state with response and message history

**Input State**:
```python
{
    "prompt": "You are a helpful assistant...",
    ...
}
```

**Output State**:
```python
{
    "response": "Machine learning is a subset of AI...",
    "messages": [
        SystemMessage(...),
        HumanMessage(...),
        AIMessage(...)
    ],
    ...
}
```

**Code Location**: `src/workflows/rag_workflow.py` lines 149-174

---

## Workflow Graph Structure

The graph is built in `_build_graph()` method:

```python
workflow = StateGraph(RAGState)

# Add nodes
workflow.add_node("retrieve", self.retrieve_node)
workflow.add_node("format_context", self.format_context_node)
workflow.add_node("create_prompt", self.create_prompt_node)
workflow.add_node("generate_response", self.generate_response_node)

# Define edges (linear flow)
workflow.set_entry_point("retrieve")
workflow.add_edge("retrieve", "format_context")
workflow.add_edge("format_context", "create_prompt")
workflow.add_edge("create_prompt", "generate_response")
workflow.add_edge("generate_response", END)
```

## State Schema

The workflow uses `RAGState` TypedDict:

```python
class RAGState(TypedDict):
    query: str                                    # User's original query
    retrieved_context: list[dict]                # Documents from ChromaDB
    formatted_context: str                        # Formatted text of documents
    prompt: str                                   # Final prompt for LLM
    response: str                                 # LLM-generated response
    messages: Sequence                            # Conversation history
```

## Execution Flow

1. **Start**: User query enters at `retrieve` node
2. **retrieve**: Queries ChromaDB → updates `retrieved_context`
3. **format_context**: Formats documents → updates `formatted_context`
4. **create_prompt**: Builds prompt → updates `prompt`
5. **generate_response**: Calls LLM → updates `response` and `messages`
6. **End**: Returns final state with response

## Visual Flow Diagram

```
┌─────────────┐
│ User Query  │
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│   retrieve      │ ← Queries ChromaDB
│   Node          │ ← Returns top 5 docs
└──────┬──────────┘
       │ retrieved_context
       ▼
┌─────────────────┐
│ format_context  │ ← Formats documents
│   Node          │ ← Creates readable text
└──────┬──────────┘
       │ formatted_context
       ▼
┌─────────────────┐
│ create_prompt   │ ← Combines query + context
│   Node          │ ← Creates final prompt
└──────┬──────────┘
       │ prompt
       ▼
┌─────────────────┐
│generate_response │ ← Invokes Groq LLM
│   Node           │ ← Generates answer
└──────┬──────────┘
       │ response
       ▼
┌─────────────┐
│    END      │
└─────────────┘
```

## Key Features

### State Persistence
- Each node receives the full state
- Nodes update only their relevant fields
- State is passed through the entire workflow

### Error Handling
- Each node can handle errors independently
- Empty results are handled gracefully
- State always maintains structure

### Extensibility
- Easy to add new nodes
- Can add conditional logic
- Can add loops or parallel processing

## Example: Adding a New Node

To add a new node (e.g., "validate_query"):

```python
def validate_query_node(self, state: RAGState) -> RAGState:
    """Validate the query before processing."""
    query = state["query"]
    if not query or len(query) < 3:
        return {**state, "response": "Query too short"}
    return state

# In _build_graph():
workflow.add_node("validate", self.validate_query_node)
workflow.set_entry_point("validate")
workflow.add_edge("validate", "retrieve")
```

## Summary

The RAG workflow has **4 nodes**:

1. **retrieve** - Gets documents from ChromaDB
2. **format_context** - Formats documents into text
3. **create_prompt** - Builds the LLM prompt
4. **generate_response** - Generates the final answer

All nodes work together in a linear pipeline, with state flowing through each step.



