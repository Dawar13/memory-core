from storage.schemas import Memory, MemoryType
from storage.metadata_store import MetadataStore

# use in-memory SQLite for testing
store = MetadataStore(":memory:")

m = Memory(
    type=MemoryType.event,
    actor="agent",
    content="Test memory"
)

store.insert_memory(m)

fetched = store.fetch_memory(m.memory_id)
assert fetched is not None
assert fetched.content == "Test memory"

store.delete_memory(m.memory_id)
assert store.fetch_memory(m.memory_id) is None

print("✅ metadata_store test passed")
