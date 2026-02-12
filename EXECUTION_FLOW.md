# Step-by-Step Execution Flow (with Code Snippets)

This document walks through the end-to-end execution flow when you run the interactive RAG app and submit a query.

---

## High-Level Flow

```
interactive_rag.py (entry)
    → MCPClientLangGraphDirect.process_query(query)
    → RAGWorkflow.arun(query)
    → LangGraph: retrieve → format_context → create_prompt → generate_response
    → result back to interactive_rag.py
```

---

## Step 1: Entry Point — `interactive_rag.py`

Running `python interactive_rag.py` starts the async main and the interactive loop.

**Code:**

```python
# interactive_rag.py
async def main():
    try:
        app = InteractiveRAG()
        await app.run()
    ...

if __name__ == "__main__":
    asyncio.run(main())
```

`InteractiveRAG.__init__` creates the RAG client and the LangGraph client:

```python
# interactive_rag.py (lines 13–19)
def __init__(self):
    self.rag_client = ChromaRAGClient()
    print("✓ ChromaDB connected")
    self.client = MCPClientLangGraphDirect(rag_client=self.rag_client)
```

When you type a question (e.g. `What is machine learning?`), the loop calls:

```python
# interactive_rag.py (lines 61–63)
result = await self.client.process_query(query)
```

So the next step is the client’s `process_query`.

---

## Step 2: Client — `MCPClientLangGraphDirect.process_query`

The direct client simply forwards the query to the workflow’s async run.

**Code:**

```python
# mcp_client/client_with_langgraph.py (lines 148–157)
async def process_query(self, query: str) -> dict:
    return await self.workflow.arun(query)
```

The `workflow` is a `RAGWorkflow` built with the same `rag_client` (ChromaDB) and optional `llm_model`. So execution moves into the workflow.

---

## Step 3: Workflow — `RAGWorkflow.arun(query)`

The workflow builds the initial state and invokes the compiled LangGraph.

**Code:**

```python
# src/workflows/rag_workflow.py (lines 197–217)
async def arun(self, query: str) -> dict:
    initial_state = {
        "query": query,
        "retrieved_context": [],
        "formatted_context": "",
        "prompt": "",
        "response": "",
        "messages": []
    }
    result = await self.graph.ainvoke(initial_state)
    return result
```

The graph was built in `__init__` via `_build_graph()` and compiled. So `graph.ainvoke(initial_state)` runs the four nodes in order.

---

## Step 4: Graph Structure — How Nodes Are Wired

**Code:**

```python
# src/workflows/rag_workflow.py (lines 51–68)
def _build_graph(self) -> StateGraph:
    workflow = StateGraph(RAGState)
    workflow.add_node("retrieve", self.retrieve_node)
    workflow.add_node("format_context", self.format_context_node)
    workflow.add_node("create_prompt", self.create_prompt_node)
    workflow.add_node("generate_response", self.generate_response_node)
    workflow.set_entry_point("retrieve")
    workflow.add_edge("retrieve", "format_context")
    workflow.add_edge("format_context", "create_prompt")
    workflow.add_edge("create_prompt", "generate_response")
    workflow.add_edge("generate_response", END)
    return workflow.compile()
```

Execution order: **retrieve → format_context → create_prompt → generate_response → END**.

---

## Step 5: Node 1 — `retrieve_node` (ChromaDB retrieval)

**Input state:** `query` set; `retrieved_context` empty.

**Code:**

```python
# src/workflows/rag_workflow.py (lines 70–86)
def retrieve_node(self, state: RAGState) -> RAGState:
    query = state["query"]
    retrieved_docs = self.rag_client.query(query, n_results=5)
    return {
        **state,
        "retrieved_context": retrieved_docs
    }
```

Under the hood, `ChromaRAGClient.query` embeds the query and queries ChromaDB:

```python
# mcp_server/rag/chroma_client.py (lines 80–110, simplified)
def query(self, query_text: str, n_results: int = 5) -> List[Dict]:
    query_embedding = self.embedding_model.encode(query_text).tolist()
    results = self.collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results
    )
    # Format as list of {content, metadata, distance, id}
    ...
    return formatted_results
```

**Output state:** Same as input, but `retrieved_context` is a list of up to 5 document dicts.

---

## Step 6: Node 2 — `format_context_node` (Format docs for prompt)

**Input state:** `retrieved_context` populated (or empty).

**Code:**

```python
# src/workflows/rag_workflow.py (lines 88–119)
def format_context_node(self, state: RAGState) -> RAGState:
    context_docs = state["retrieved_context"]
    if not context_docs:
        formatted = "No relevant context found in the knowledge base."
    else:
        formatted_parts = []
        for i, doc in enumerate(context_docs, 1):
            content = doc.get("content", doc.get("text", ""))
            metadata = doc.get("metadata", {})
            formatted_parts.append(f"Document {i}:")
            formatted_parts.append(f"  Content: {content}")
            if metadata:
                formatted_parts.append(f"  Metadata: {metadata}")
            formatted_parts.append("")
        formatted = "\n".join(formatted_parts)
    return {
        **state,
        "formatted_context": formatted
    }
```

**Output state:** `formatted_context` is a single string (e.g. `"Document 1:\n  Content: ...\n  Metadata: {...}\n\nDocument 2: ..."`).

---

## Step 7: Node 3 — `create_prompt_node` (Build LLM prompt)

**Input state:** `query`, `formatted_context` set.

**Code:**

```python
# src/workflows/rag_workflow.py (lines 121–146)
def create_prompt_node(self, state: RAGState) -> RAGState:
    query = state["query"]
    context = state["formatted_context"]
    prompt = f"""You are a helpful assistant that answers questions based on the provided context from a knowledge base.

Context from knowledge base:
{context}

User Query: {query}

Please provide a comprehensive answer based on the context above. If the context doesn't contain enough information to answer the query, please say so. Be specific and cite relevant information from the context when possible."""
    return {
        **state,
        "prompt": prompt
    }
```

**Output state:** `prompt` is the full string sent to the LLM.

---

## Step 8: Node 4 — `generate_response_node` (Call Groq LLM)

**Input state:** `prompt` set.

**Code:**

```python
# src/workflows/rag_workflow.py (lines 148–173)
def generate_response_node(self, state: RAGState) -> RAGState:
    prompt = state["prompt"]
    messages = [
        SystemMessage(content="You are a helpful assistant that provides accurate answers based on provided context."),
        HumanMessage(content=prompt)
    ]
    response = self.llm.invoke(messages)
    response_text = response.content if hasattr(response, 'content') else str(response)
    return {
        **state,
        "response": response_text,
        "messages": messages + [AIMessage(content=response_text)]
    }
```

`self.llm` is a `ChatGroq` instance (created in `RAGWorkflow.__init__`). So this step calls the Groq API and then updates state with `response` and `messages`.

**Output state:** Full state including `response` (answer text) and `messages` (system + human + AI).

---

## Step 9: Back to Interactive Loop — Display Result

After `graph.ainvoke` returns, the result is the final state. It flows back:

`RAGWorkflow.arun` → `MCPClientLangGraphDirect.process_query` → `InteractiveRAG.process_query`.

**Code:**

```python
# interactive_rag.py (lines 66–88)
result = await self.client.process_query(query)
retrieved_count = len(result.get('retrieved_context', []))
# ... print retrieved count, optional context ...
response = result.get('response', 'No response generated')
print(f"\n{response}\n")
self.last_result = result
```

So the same `result` dict that came from the workflow is used to show “Retrieved Documents”, “Response”, and to support `/context` and `/verbose`.

---

## End-to-End Data Flow (State)

| Step | Node / Layer        | Key state changes |
|------|---------------------|-------------------|
| 0    | `arun`              | `initial_state` with `query`, rest empty |
| 1    | `retrieve_node`     | `retrieved_context` = list of docs from ChromaDB |
| 2    | `format_context_node` | `formatted_context` = one string |
| 3    | `create_prompt_node`  | `prompt` = full prompt string |
| 4    | `generate_response_node` | `response` = LLM text, `messages` = full chat |
| 5    | Back to UI           | `result` = final state; UI reads `response`, `retrieved_context` |

---

## File Reference Summary

| Purpose | File |
|--------|------|
| Entry, interactive loop | `interactive_rag.py` |
| Client that calls workflow | `mcp_client/client_with_langgraph.py` (`MCPClientLangGraphDirect`) |
| Graph + 4 nodes | `src/workflows/rag_workflow.py` |
| ChromaDB + embeddings | `mcp_server/rag/chroma_client.py` |

This is the complete step-by-step execution flow with the relevant code snippets.
