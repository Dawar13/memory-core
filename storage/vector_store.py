from typing import List
import chromadb
import os


class VectorStore:
    """
    Persistent vector store using ChromaDB.
    
    Guarantees:
    - Vectors are persisted to disk (chroma_store/)
    - Same collection name ("memories") is used across restarts
    - Uses modern Chroma PersistentClient (no deprecated persist() calls)
    - Debug logging tracks collection size for troubleshooting
    """
    
    PERSIST_PATH = "chroma_store"
    COLLECTION_NAME = "memories"
    
    def __init__(
        self,
        collection_name: str = None,
        persist_path: str = None
    ):
        # Use class defaults if not provided
        collection_name = collection_name or self.COLLECTION_NAME
        persist_path = persist_path or self.PERSIST_PATH
        
        # Ensure persist directory exists
        os.makedirs(persist_path, exist_ok=True)
        
        # Create persistent client (modern Chroma approach)
        # This ensures all writes go to disk automatically
        self.client = chromadb.PersistentClient(path=persist_path)
        
        # Get or create collection - uses same name every time
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        
        # Debug: log initial state
        count = self.collection.count()
        print(f"[VectorStore INIT] Collection '{collection_name}' loaded with {count} vectors from {persist_path}")

    def add(self, text: str, memory_id: str):
        """Add a document to the vector store."""
        self.collection.add(
            documents=[text],
            ids=[memory_id]
        )
        count = self.collection.count()
        print(f"[VectorStore ADD] Added '{memory_id}'. Collection now has {count} vectors")

    def search(self, query: str, k: int = 5) -> List[str]:
        """Search for similar documents. Returns list of memory IDs."""
        count = self.collection.count()
        print(f"[VectorStore SEARCH] Querying collection with {count} vectors. Query: '{query}'")
        
        if count == 0:
            print(f"[VectorStore SEARCH] WARNING: Collection is empty! No vectors to search.")
            return []
        
        results = self.collection.query(
            query_texts=[query],
            n_results=min(k, count)  # Can't request more than available
        )
        
        retrieved_ids = results["ids"][0] if results["ids"] else []
        print(f"[VectorStore SEARCH] Retrieved {len(retrieved_ids)} results: {retrieved_ids}")
        return retrieved_ids

    def delete(self, memory_id: str):
        """Delete a document by ID."""
        self.collection.delete(ids=[memory_id])
        count = self.collection.count()
        print(f"[VectorStore DELETE] Deleted '{memory_id}'. Collection now has {count} vectors")

    def delete_all(self):
        """Delete all documents in the collection."""
        old_count = self.collection.count()
        self.collection.delete(where={})
        print(f"[VectorStore DELETE_ALL] Cleared {old_count} vectors")
