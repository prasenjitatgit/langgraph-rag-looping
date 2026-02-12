"""Script to delete all data from ChromaDB."""

import os
import shutil
from pathlib import Path
from dotenv import load_dotenv
from src.rag.chroma_client import ChromaRAGClient

load_dotenv()


def delete_chroma_collection():
    """Delete the ChromaDB collection (recreates empty collection)."""
    
    # Get configuration
    persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
    collection_name = os.getenv("CHROMA_COLLECTION_NAME", "rag_collection")
    
    try:
        rag_client = ChromaRAGClient(
            persist_dir=persist_dir,
            collection_name=collection_name
        )
        
        # Check if collection exists and has data
        try:
            rag_client.query("test", n_results=1)
        except Exception:
            pass
        rag_client.delete_collection()
        print(f"Collection '{collection_name}' deleted and recreated (empty).")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def delete_all_documents():
    """Delete all documents from the collection without deleting the collection itself."""
    persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
    collection_name = os.getenv("CHROMA_COLLECTION_NAME", "rag_collection")
    try:
        import chromadb
        from chromadb.config import Settings
        
        # Initialize ChromaDB client directly
        client = chromadb.PersistentClient(
            path=persist_dir,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get the collection
        try:
            collection = client.get_collection(name=collection_name)
        except Exception:
            print(f"Collection '{collection_name}' does not exist.")
            return False
        try:
            client.delete_collection(name=collection_name)
            client.create_collection(name=collection_name)
            print(f"All documents deleted from '{collection_name}'.")
            
            return True
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            return False
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def delete_chroma_database():
    """Delete the entire ChromaDB database directory."""
    print("=" * 60)
    print("ChromaDB Database Deletion")
    print("=" * 60)
    
    # Get configuration
    persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
    persist_path = Path(persist_dir)
    
    print(f"Database directory: {persist_dir}\n")
    
    if not persist_path.exists():
        print(f"⚠ Database directory does not exist: {persist_dir}")
        return False
    
    try:
        # Confirm deletion
        shutil.rmtree(persist_path)
        print("Database directory deleted.")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False


def main():
    """Main function with options."""
    import sys
    
    print("1. Delete collection  2. Delete all documents  3. Delete database  4. Cancel")
    choice = input("Choice (1/2/3/4): ").strip()
    if choice == "1":
        delete_chroma_collection()
    elif choice == "2":
        delete_all_documents()
    elif choice == "3":
        if input("Delete entire database? (yes/no): ").strip().lower() == "yes":
            delete_chroma_database()
    elif choice != "4":
        print("Invalid choice.")


def quick_delete_collection():
    """Quick function to delete collection without prompts."""
    return delete_chroma_collection()


def quick_delete_database():
    """Quick function to delete entire database without prompts."""
    return delete_chroma_database()


if __name__ == "__main__":
    # Check for command line arguments
    import sys
    
    if len(sys.argv) > 1:
        mode = sys.argv[1].lower()
        
        if mode == "collection":
            delete_chroma_collection()
        elif mode == "documents":
            delete_all_documents()
        elif mode == "database":
            if input("Delete entire database? (yes/no): ").strip().lower() == "yes":
                delete_chroma_database()
        elif mode == "force-database":
            # Force delete without confirmation (use with caution!)
            delete_chroma_database()
        else:
            print("Usage: delete_chroma_db.py [collection|documents|database|force-database]")
    else:
        # Interactive mode
        main()

