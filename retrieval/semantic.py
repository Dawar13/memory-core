# Semantic retrieval module
from typing import List

from storage.vector_store import VectorStore


class SemanticRetriever:
    """
    Phase 1 semantic retriever.

    Responsibility:
    - Take a natural language query
    - Return candidate memory IDs using vector similarity
    """

    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store

    def retrieve(self, query: str, k: int = 5) -> List[str]:
        """
        Retrieve top-k candidate memory IDs for a query.
        """

        if not query or not query.strip():
            return []

        memory_ids = self.vector_store.search(
            query=query,
            k=k
        )

        return memory_ids
