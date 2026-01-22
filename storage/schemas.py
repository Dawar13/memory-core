# Schemas module
from enum import Enum
from typing import List, Optional
from uuid import uuid4
from datetime import datetime

from pydantic import BaseModel, Field, validator


class MemoryType(str, Enum):
    event = "event"
    decision = "decision"
    action = "action"
    feedback = "feedback"


class Memory(BaseModel):
    # ---- identity ----
    memory_id: str = Field(default_factory=lambda: str(uuid4()))

    # ---- classification ----
    type: MemoryType
    actor: str = Field(..., description="human | agent | system")

    # ---- content ----
    content: str = Field(..., min_length=1)

    # ---- metadata ----
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    tags: List[str] = Field(default_factory=list)

    # ---- vector reference (filled later) ----
    embedding_id: Optional[str] = None

    @validator("actor")
    def validate_actor(cls, v):
        if not v.strip():
            raise ValueError("actor cannot be empty")
        return v.lower()

    @validator("tags", each_item=True)
    def validate_tags(cls, v):
        if not v.strip():
            raise ValueError("tags cannot be empty strings")
        return v.lower()

    model_config = {
        "from_attributes": True,
        "str_strip_whitespace": True
    }
