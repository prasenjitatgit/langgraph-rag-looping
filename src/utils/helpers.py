"""Helper utility functions."""

from typing import List, Dict, Any


def format_rag_results(results: List[Dict[str, Any]]) -> str:
    """
    Format RAG results into a readable string.
    
    Args:
        results: List of RAG result dictionaries
        
    Returns:
        Formatted string
    """
    if not results:
        return "No results found."
    
    formatted = []
    for i, result in enumerate(results, 1):
        formatted.append(f"Result {i}:")
        formatted.append(f"  Content: {result.get('content', 'N/A')}")
        if result.get('metadata'):
            formatted.append(f"  Metadata: {result['metadata']}")
        formatted.append("")
    
    return "\n".join(formatted)


def validate_query(query: str) -> bool:
    """
    Validate user query.
    
    Args:
        query: User query string
        
    Returns:
        True if valid, False otherwise
    """
    return bool(query and query.strip())



