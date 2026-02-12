"""Tests for ChromaDB RAG client."""

import pytest
from src.rag.chroma_client import ChromaRAGClient


@pytest.fixture
def rag_client():
    """Create a test RAG client."""
    return ChromaRAGClient(
        persist_dir="./test_chroma_db",
        collection_name="test_collection"
    )


def test_add_documents(rag_client):
    """Test adding documents to ChromaDB."""
    documents = ["Test document 1", "Test document 2"]
    rag_client.add_documents(documents)
    
    # Verify documents were added
    results = rag_client.query("Test", n_results=2)
    assert len(results) > 0


def test_query(rag_client):
    """Test querying ChromaDB."""
    # Add test documents first
    documents = [
        "Machine learning is a subset of AI",
        "Python is a programming language"
    ]
    rag_client.add_documents(documents)
    
    # Query
    results = rag_client.query("machine learning", n_results=1)
    assert len(results) > 0
    assert "machine learning" in results[0]['content'].lower()



