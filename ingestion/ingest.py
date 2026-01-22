# Ingestion module
from typing import Any

from ingestion.normalizers import normalize_input
from storage.metadata_store import MetadataStore
from storage.vector_store import VectorStore
from storage.schemas import Memory


class MemoryIngestor:
    """
    Orchestrates the write path:
    raw input -> Memory -> metadata store + vector store
    """

    def __init__(
        self,
        metadata_store: MetadataStore,
        vector_store: VectorStore,
    ):
        self.metadata_store = metadata_store
        self.vector_store = vector_store

    def ingest(self, raw_input: Any) -> Memory:
        """
        Ingest raw input into memory system.

        Steps:
        1. Normalize raw input into Memory
        2. Persist metadata
        3. Persist embedding (vector store)
        """

        # 1. Normalize
        memory = normalize_input(raw_input)

        # 2. Store metadata (source of truth)
        self.metadata_store.insert_memory(memory)

        # 3. Store vector (similarity layer)
        self.vector_store.add(
            text=memory.content,
            memory_id=memory.memory_id
        )

        return memory
