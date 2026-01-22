from ingestion.ingest import MemoryIngestor
from storage.metadata_store import MetadataStore
from storage.vector_store import VectorStore

metadata_store = MetadataStore(":memory:")
vector_store = VectorStore()

ingestor = MemoryIngestor(
    metadata_store=metadata_store,
    vector_store=vector_store
)

memory = ingestor.ingest("Decision: prioritize latency over cost")

# Verify metadata persistence
fetched = metadata_store.fetch_memory(memory.memory_id)
assert fetched is not None
assert "latency" in fetched.content.lower()

# Verify vector retrieval
results = vector_store.search("What did we decide?")
assert memory.memory_id in results

print("✅ ingest test passed")
