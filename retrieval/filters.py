# Filters module
from typing import List, Optional
from datetime import datetime, timedelta

from storage.metadata_store import MetadataStore
from storage.schemas import MemoryType, Memory


class MemoryFilter:
    """
    Deterministic filtering over candidate memory IDs.
    """

    def __init__(self, metadata_store: MetadataStore):
        self.metadata_store = metadata_store

    def filter(
        self,
        memory_ids: List[str],
        memory_type: Optional[MemoryType] = None,
        actor: Optional[str] = None,
        since_days: Optional[int] = None,
        tags: Optional[List[str]] = None,
    ) -> List[Memory]:
        """
        Apply hard filters on candidate memory IDs.
        Returns Memory objects that pass filters.
        """

        results: List[Memory] = []

        for memory_id in memory_ids:
            memory = self.metadata_store.fetch_memory(memory_id)
            if not memory:
                continue

            # Filter by type
            if memory_type and memory.type != memory_type:
                continue

            # Filter by actor
            if actor and memory.actor != actor.lower():
                continue

            # Filter by recency
            if since_days is not None:
                cutoff = datetime.utcnow() - timedelta(days=since_days)
                if memory.timestamp < cutoff:
                    continue

            # Filter by tags
            if tags:
                if not set(tags).issubset(set(memory.tags)):
                    continue

            results.append(memory)

        return results
