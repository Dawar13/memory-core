# Scorer module
from typing import List
from datetime import datetime
import math

from storage.schemas import Memory


class MemoryScorer:
    """
    Phase 1 memory scorer.

    Ranks Memory objects using:
    - recency decay
    - confidence weighting

    This file MUST remain deterministic.
    """

    def __init__(
        self,
        recency_half_life_hours: float = 72.0,
        confidence_weight: float = 1.0,
    ):
        """
        recency_half_life_hours:
            Time after which a memory's recency score halves.

        confidence_weight:
            Controls how much confidence influences final score.
        """
        self.recency_half_life_hours = recency_half_life_hours
        self.confidence_weight = confidence_weight

    def _recency_score(self, timestamp: datetime) -> float:
        """
        Compute recency decay score using exponential decay.

        Score ∈ (0, 1]
        """
        now = datetime.utcnow()
        age_seconds = (now - timestamp).total_seconds()
        age_hours = age_seconds / 3600

        # exponential decay
        decay = math.exp(
            -math.log(2) * age_hours / self.recency_half_life_hours
        )

        return decay

    def _confidence_score(self, confidence: float) -> float:
        """
        Confidence is already normalized [0,1].
        We optionally scale its influence.
        """
        return confidence ** self.confidence_weight

    def score(self, memories: List[Memory]) -> List[Memory]:
        """
        Rank memories by final score.

        final_score =
            recency_score * confidence_score
        """

        scored = []

        for memory in memories:
            recency = self._recency_score(memory.timestamp)
            confidence = self._confidence_score(memory.confidence)

            final_score = recency * confidence

            scored.append((final_score, memory))

        # sort descending by score
        scored.sort(key=lambda x: x[0], reverse=True)

        # return only Memory objects
        return [memory for _, memory in scored]
