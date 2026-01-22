# Agent wrapper module

from retrieval.semantic import SemanticRetriever
from retrieval.filters import MemoryFilter
from retrieval.scorer import MemoryScorer
from ingestion.ingest import MemoryIngestor
from storage.metadata_store import MetadataStore
from storage.vector_store import VectorStore


# Dummy LLM function (replace with OpenAI later)
def llm(prompt: str) -> str:
    return f"[LLM RESPONSE]\n{prompt}"


class MemoryAwareAgent:
    def __init__(self):
        self.metadata_store = MetadataStore("memory.db")
        self.vector_store = VectorStore()

        self.ingestor = MemoryIngestor(
            self.metadata_store,
            self.vector_store
        )
        self.retriever = SemanticRetriever(self.vector_store)
        self.filterer = MemoryFilter(self.metadata_store)
        self.scorer = MemoryScorer()

    def run(self, user_prompt: str) -> str:
        # 1. Retrieve memory
        candidate_ids = self.retriever.retrieve(user_prompt)
        memories = self.filterer.filter(candidate_ids)
        ranked = self.scorer.score(memories)

        # 🔍 DEBUG: inspect retrieved memories
        print("Retrieved memories:", [m.content for m in ranked])

        # 2. Build context
        context = "\n".join(
            f"- {m.content}" for m in ranked[:3]
        )

        augmented_prompt = f"""
You are an AI assistant.

Relevant past context:
{context if context else 'None'}

User request:
{user_prompt}
"""

        # 3. Call LLM
        response = llm(augmented_prompt)

        # 4. Store ONLY memory-worthy inputs
        if user_prompt.lower().startswith(("decision:", "action:", "feedback:")):
            self.ingestor.ingest(user_prompt)

        return response
