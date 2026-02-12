"""Script to inspect and display documents in ChromaDB."""

import os
from dotenv import load_dotenv
from src.rag.chroma_client import ChromaRAGClient
import chromadb
from chromadb.config import Settings

load_dotenv()


def inspect_collection():
    """Inspect the ChromaDB collection and display all documents."""
    persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
    collection_name = os.getenv("CHROMA_COLLECTION_NAME", "rag_collection")
    try:
        # Initialize ChromaDB client directly for inspection
        client = chromadb.PersistentClient(
            path=persist_dir,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get the collection
        try:
            collection = client.get_collection(name=collection_name)
        except Exception as e:
            print(f"Collection not found: {e}. Run: python setup_knowledge_base.py")
            return
        try:
            count = collection.count()
        except Exception as e:
            print(f"Could not get count: {e}")
            count = None
        if count == 0:
            print("Collection is empty.")
            return
        
        peek_results = None
        try:
            # ChromaDB doesn't have a direct "get all" method
            # We'll use peek to get a sample, then query with a broad search
            if count and count > 0:
                # Try to get all documents by querying with empty or broad query
                # Note: This is a workaround - ChromaDB doesn't support "get all" directly
                
                # Use peek to get some documents
                peek_results = collection.peek(limit=min(count, 100))
                
                if peek_results and peek_results.get('ids'):
                    ids = peek_results['ids']
                    documents = peek_results.get('documents', [])
                    metadatas = peek_results.get('metadatas', [])
                    for i, (doc_id, doc_text, metadata) in enumerate(
                        zip(ids, documents, metadatas), 1
                    ):
                        print(f"[{i}] {doc_id}: {doc_text[:200]}{'...' if len(doc_text) > 200 else ''}")
                        if metadata:
                            print(f"    {metadata}")
                    if count and count > len(ids):
                        print(f"... and {count - len(ids)} more")
                
        except Exception as e:
            print(f"❌ Error retrieving documents: {e}")
            import traceback
            traceback.print_exc()
        
        # Show document types/categories
        print("\n" + "=" * 60)
        print("Document Categories (from metadata):")
        print("=" * 60)
        
        try:
            if peek_results and peek_results.get('metadatas'):
                categories = {}
                for metadata in peek_results['metadatas']:
                    if metadata:
                        # Extract topic or type
                        topic = metadata.get('topic', 'unknown')
                        doc_type = metadata.get('type', 'unknown')
                        category = f"{topic} ({doc_type})"
                        categories[category] = categories.get(category, 0) + 1
                
                if categories:
                    for category, count in sorted(categories.items()):
                        print(f"  • {category}: {count} document(s)")
                else:
                    print("  No metadata categories found")
            else:
                print("  No metadata available")
        except Exception as e:
            print(f"⚠ Could not analyze categories: {e}")
    
    except Exception as e:
        print(f"❌ Error inspecting collection: {e}")
        import traceback
        traceback.print_exc()


def show_sample_queries():
    """Show what documents would be retrieved for sample queries."""
    print("\n" + "=" * 60)
    print("Sample Query Results:")
    print("=" * 60)
    
    rag_client = ChromaRAGClient()
    
    sample_queries = [
        "machine learning",
        "vector database",
        "RAG",
        "LangGraph"
    ]
    
    for query in sample_queries:
        print(f"\n🔍 Query: '{query}'")
        print("-" * 60)
        try:
            results = rag_client.query(query, n_results=3)
            if results:
                for i, result in enumerate(results, 1):
                    content = result.get('content', '')
                    preview = content[:100] + "..." if len(content) > 100 else content
                    print(f"  [{i}] {preview}")
                    if result.get('metadata'):
                        print(f"      Metadata: {result['metadata']}")
            else:
                print("  No results found")
        except Exception as e:
            print(f"  Error: {e}")


def main():
    """Main function."""
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == '--queries':
        show_sample_queries()
    else:
        inspect_collection()
        print("\n" + "=" * 60)
        print("Tip: Run with --queries to see sample query results")
        print("=" * 60)


if __name__ == "__main__":
    main()

