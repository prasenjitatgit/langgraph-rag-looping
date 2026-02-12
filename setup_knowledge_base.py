"""Setup script to populate the ChromaDB knowledge base with sample documents."""

from src.rag.chroma_client import ChromaRAGClient


def setup_knowledge_base():
    """Add sample documents to the knowledge base."""
    rag_client = ChromaRAGClient()
    # Sample documents
    documents = [
                "Embeddings are vector representations of text that capture semantic meaning for similarity search."
    ]
    
    metadatas = [
        {"topic": "ml", "type": "definition", "source": "intro"},
        {"topic": "dl", "type": "definition", "source": "intro"},
        {"topic": "nlp", "type": "definition", "source": "intro"},
        {"topic": "databases", "type": "definition", "source": "intro"},
        {"topic": "rag", "type": "definition", "source": "intro"},
        {"topic": "langgraph", "type": "definition", "source": "intro"},
        {"topic": "chromadb", "type": "definition", "source": "intro"},
        {"topic": "groq", "type": "definition", "source": "intro"},
        {"topic": "embeddings", "type": "definition", "source": "intro"},
        {"topic": "embeddings", "type": "definition", "source": "intro"}
    ]
    
    rag_client.add_documents(documents=documents, metadatas=metadatas)
    print(f"Added {len(documents)} documents. Run: python interactive_rag.py or python api_server.py")


if __name__ == "__main__":
    setup_knowledge_base()



