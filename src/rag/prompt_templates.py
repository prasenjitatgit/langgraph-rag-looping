"""Prompt templates for RAG pipeline."""

RAG_PROMPT_TEMPLATE = """You are a helpful assistant that answers questions based on the provided context from a knowledge base.

Context from knowledge base:
{context}

User Query: {query}

Please provide a comprehensive answer based on the context above. If the context doesn't contain enough information to answer the query, please say so. Be specific and cite relevant information from the context when possible."""

SYSTEM_MESSAGE = "You are a helpful assistant that provides accurate answers based on provided context."


def format_rag_prompt(query: str, context: str) -> str:
    """
    Format a RAG prompt with query and context.
    
    Args:
        query: User query
        context: Retrieved context
        
    Returns:
        Formatted prompt
    """
    return RAG_PROMPT_TEMPLATE.format(query=query, context=context)



