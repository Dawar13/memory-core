from ingestion.ingest import MemoryIngestor
from storage.metadata_store import MetadataStore
from storage.vector_store import VectorStore
from retrieval.semantic import SemanticRetriever

# Setup stores
metadata_store = MetadataStore(":memory:")
vector_store = VectorStore()

# Ingest some memories
ingestor = MemoryIngestor(metadata_store, vector_store)

m1 = ingestor.ingest("Decision: optimize latency over cost")
m2 = ingestor.ingest("User complained about slow response time")
m3 = ingestor.ingest("We deployed a new caching layer")

# Create retriever
retriever = SemanticRetriever(vector_store)

results = retriever.retrieve("What decisions did we make?")

print(results)

assert m1.memory_id in results

print(" semantic retrieval test passed")
