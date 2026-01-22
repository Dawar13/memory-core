# Normalizers module
from typing import Any, Dict
from datetime import datetime

from storage.schemas import Memory, MemoryType


def detect_type(raw_input: Any) -> MemoryType:
    """
    Heuristic detection of memory type.
    This is intentionally simple for Phase 1.
    """

    if isinstance(raw_input, dict):
        if raw_input.get("type") in MemoryType.__members__:
            return MemoryType(raw_input["type"])

        if "decision" in raw_input.get("content", "").lower():
            return MemoryType.decision

        if raw_input.get("outcome") or raw_input.get("feedback"):
            return MemoryType.feedback

    if isinstance(raw_input, str):
        text = raw_input.lower()
        if text.startswith("decision:"):
            return MemoryType.decision
        if text.startswith("action:"):
            return MemoryType.action
        if text.startswith("feedback:"):
            return MemoryType.feedback

    return MemoryType.event


def detect_actor(raw_input: Any) -> str:
    """
    Extract actor if explicitly provided, else default to 'agent'.
    """

    if isinstance(raw_input, dict):
        actor = raw_input.get("actor")
        if actor:
            return actor

    return "agent"


def estimate_confidence(raw_input: Any) -> float:
    """
    Phase 1 confidence estimation.
    No ML, no LLMs, just heuristics.
    """

    if isinstance(raw_input, dict):
        if "confidence" in raw_input:
            try:
                return float(raw_input["confidence"])
            except ValueError:
                pass

    return 0.5


def extract_content(raw_input: Any) -> str:
    """
    Extract human-readable content.
    """

    if isinstance(raw_input, str):
        return raw_input.strip()

    if isinstance(raw_input, dict):
        if "content" in raw_input:
            return str(raw_input["content"]).strip()

        # fallback: stringify the dict
        return str(raw_input)

    return str(raw_input)


def normalize_input(raw_input: Any) -> Memory:
    """
    Convert raw input into a validated Memory object.
    """

    memory = Memory(
        type=detect_type(raw_input),
        actor=detect_actor(raw_input),
        content=extract_content(raw_input),
        confidence=estimate_confidence(raw_input),
        timestamp=datetime.utcnow(),
        tags=raw_input.get("tags", []) if isinstance(raw_input, dict) else []
    )

    return memory
