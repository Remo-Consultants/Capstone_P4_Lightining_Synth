"""
Data schema for a single synthetic record.

Each row is a record with columns as defined below; used by the writer
and validated at generation time.
"""
from __future__ import annotations

from typing import Literal, TypedDict

ModelSize = Literal["1B", "3B", "8B", "70B"]

Language = Literal[
    "en", "hi", "ta", "te", "kn", "bn", "pa", "mr", "ml", "ur", "as", "gu", "rj"
]

# Layer IDs from configs/layers.yml (Foundation, Reasoning, Generation, Applied)
LayerID = Literal[
    "FND-LEX-HI", "FND-LEX-TA", "FND-LEX-TE", "FND-LEX-KN", "FND-LEX-BN", "FND-LEX-PA",
    "FND-SEM", "FND-MORPH",
    "RSN-MATH-ADV", "RSN-PHYSICS", "RSN-CHEMISTRY", "RSN-BIOLOGY",
    "RSN-LEGAL", "RSN-ETHICS", "RSN-LOGIC", "RSN-CAUSAL",
    "GEN-SUMM", "GEN-PARA", "GEN-CREATIVE",
    "APP-CODE", "APP-LAW", "APP-POLITICS", "APP-NEWS", "APP-SCIENCE", "APP-RAG", "APP-TRANSLATE",
]

TokenLength = Literal[1024, 2048, 4096, 8192, 16384, 32768]


class Record(TypedDict):
    """A single synthetic data record (one COT paragraph)."""

    id: str
    model_size: str  # ModelSize
    language: str  # ISO-639-1 (Language)
    domain: str
    cot_id: str  # LayerID
    cot_style: str
    text: str
    token_len: int
    source: Literal["synthetic", "seeded"]
    license: str
    timestamp: str  # UTC ISO-8601
