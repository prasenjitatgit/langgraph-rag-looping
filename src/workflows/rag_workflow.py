"""LangGraph RAG workflow with two-layer retry: re-prompt then re-retrieve."""

import os
from typing import TypedDict, Annotated, Sequence, Literal
from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from dotenv import load_dotenv

from src.rag.chroma_client import ChromaRAGClient

load_dotenv()

MAX_REFLECT_ITERATIONS = 2
MAX_RESPONSE_CHARS = 280  # short & crisp


class RAGState(TypedDict):
    query: str
    retrieved_context: Annotated[list, "Retrieved documents"]
    formatted_context: str
    prompt: str
    response: str
    messages: Annotated[Sequence, "Conversation messages"]
    iteration: int
    retry_instruction: str
    retry_phase: str  # "" | "prompt" | "retrieve"


class RAGWorkflow:
    """RAG: retrieve -> format -> prompt -> generate -> reflect -> (retry_prompt | retry_retrieve | end)."""

    def __init__(
        self,
        rag_client: ChromaRAGClient | None = None,
        llm_model: str | None = None,
        temperature: float = 0.7,
    ):
        self.rag_client = rag_client or ChromaRAGClient()
        self.llm_model = llm_model or os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
        self.temperature = temperature
        self.llm = ChatGroq(
            model=self.llm_model,
            temperature=self.temperature,
            groq_api_key=os.getenv("GROQ_API_KEY"),
        )
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        workflow = StateGraph(RAGState)
        workflow.add_node("retrieve", self.retrieve_node)
        workflow.add_node("format_context", self.format_context_node)
        workflow.add_node("create_prompt", self.create_prompt_node)
        workflow.add_node("generate_response", self.generate_response_node)
        workflow.add_node("reflect", self.reflect_node)

        workflow.set_entry_point("retrieve")
        workflow.add_edge("retrieve", "format_context")
        workflow.add_edge("format_context", "create_prompt")
        workflow.add_edge("create_prompt", "generate_response")
        workflow.add_edge("generate_response", "reflect")
        workflow.add_conditional_edges(
            "reflect",
            self._route_after_reflect,
            {"retry_prompt": "create_prompt", "retry_retrieve": "retrieve", "end": END},
        )

        return workflow.compile()

    def _route_after_reflect(self, state: RAGState) -> Literal["retry_prompt", "retry_retrieve", "end"]:
        phase = state.get("retry_phase") or ""
        if phase == "prompt":
            return "retry_prompt"
        if phase == "retrieve":
            return "retry_retrieve"
        return "end"

    def retrieve_node(self, state: RAGState) -> RAGState:
        query = state["query"]
        docs = self.rag_client.query(query, n_results=5)
        return {**state, "retrieved_context": docs}

    def format_context_node(self, state: RAGState) -> RAGState:
        docs = state["retrieved_context"]
        if not docs:
            formatted = "No relevant context found in the knowledge base."
        else:
            parts = []
            for i, doc in enumerate(docs, 1):
                content = doc.get("content", doc.get("text", ""))
                meta = doc.get("metadata", {})
                parts.append(f"Document {i}:\n  Content: {content}")
                if meta:
                    parts.append(f"  Metadata: {meta}")
                parts.append("")
            formatted = "\n".join(parts)
        return {**state, "formatted_context": formatted}

    def create_prompt_node(self, state: RAGState) -> RAGState:
        query = state["query"]
        context = state["formatted_context"]
        retry = state.get("retry_instruction") or ""
        base = f"""You are a helpful assistant. Answer in 2-4 short, crisp sentences only. No long paragraphs.

Context from knowledge base:
{context}

User Query: {query}

Give a short, direct answer based on the context above. If the context doesn't contain enough information, say so briefly."""
        if retry:
            base += f"\n\nPrevious response was not short/crisp enough. {retry}"
        return {**state, "prompt": base, "retry_instruction": ""}

    def generate_response_node(self, state: RAGState) -> RAGState:
        prompt = state["prompt"]
        messages = [
            SystemMessage(content="You give short, crisp answers in 2-4 sentences."),
            HumanMessage(content=prompt),
        ]
        response = self.llm.invoke(messages)
        text = response.content if hasattr(response, "content") else str(response)
        return {
            **state,
            "response": text,
            "messages": list(state.get("messages", [])) + messages + [AIMessage(content=text)],
        }

    def reflect_node(self, state: RAGState) -> RAGState:
        """Layer 1: retry with new prompt. Layer 2: retry with fresh retrieval."""
        response = (state.get("response") or "").strip()
        iteration = state.get("iteration", 0) + 1
        admits_insufficient = any(
            p in response.lower()
            for p in ("don't have enough", "context doesn't contain", "not enough information", "cannot answer", "i don't have")
        )
        too_long = len(response) > MAX_RESPONSE_CHARS
        too_short = len(response) < 40
        not_good = admits_insufficient or too_long or too_short

        if not not_good or iteration > MAX_REFLECT_ITERATIONS:
            return {**state, "iteration": iteration, "retry_instruction": "", "retry_phase": ""}
        if iteration == 1:
            return {
                **state,
                "iteration": iteration,
                "retry_instruction": "Keep the answer to 2-4 short sentences.",
                "retry_phase": "prompt",
            }
        return {
            **state,
            "iteration": iteration,
            "retry_instruction": "",
            "retry_phase": "retrieve",
        }

    def run(self, query: str) -> dict:
        initial: RAGState = {
            "query": query,
            "retrieved_context": [],
            "formatted_context": "",
            "prompt": "",
            "response": "",
            "messages": [],
            "iteration": 0,
            "retry_instruction": "",
            "retry_phase": "",
        }
        return self.graph.invoke(initial)

    async def arun(self, query: str) -> dict:
        initial: RAGState = {
            "query": query,
            "retrieved_context": [],
            "formatted_context": "",
            "prompt": "",
            "response": "",
            "messages": [],
            "iteration": 0,
            "retry_instruction": "",
            "retry_phase": "",
        }
        return await self.graph.ainvoke(initial)
