# Memory API module
from fastapi import FastAPI
from typing import List, Optional

from ingestion.ingest import MemoryIngestor
from retrieval.semantic import SemanticRetriever
from retrieval.filters import MemoryFilter
from retrieval.scorer import MemoryScorer
from storage.metadata_store import MetadataStore
from storage.vector_store import VectorStore
from storage.schemas import MemoryType

app = FastAPI()

# ---- shared infrastructure ----
metadata_store = MetadataStore("memory.db")
vector_store = VectorStore()

ingestor = MemoryIngestor(metadata_store, vector_store)
retriever = SemanticRetriever(vector_store)
filterer = MemoryFilter(metadata_store)
scorer = MemoryScorer()


@app.post("/memory/add")
def add_memory(payload: dict):
    memory = ingestor.ingest(payload)
    return {"memory_id": memory.memory_id}


@app.get("/memory/search")
def search_memory(
    query: str,
    memory_type: Optional[MemoryType] = None,
    k: int = 5
):
    candidate_ids = retriever.retrieve(query, k=k)
    filtered = filterer.filter(candidate_ids, memory_type=memory_type)
    ranked = scorer.score(filtered)

    return [
        {
            "memory_id": m.memory_id,
            "type": m.type,
            "content": m.content,
            "confidence": m.confidence,
            "timestamp": m.timestamp
        }
        for m in ranked
    ]


@app.delete("/memory/delete/{memory_id}")
def delete_memory(memory_id: str):
    metadata_store.delete_memory(memory_id)
    vector_store.delete(memory_id)
    return {"status": "deleted"}
