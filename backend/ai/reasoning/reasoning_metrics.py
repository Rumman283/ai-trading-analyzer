from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from .reasoning_modes import ReasoningMode

class ReasoningMetrics(BaseModel):
    reasoning_latency_ms: float = 0.0
    cache_hits: int = 0
    cache_misses: int = 0
    validation_failures: int = 0
    provider_used: str = "UNKNOWN"
    optimized_tokens: int = 0
    saved_tokens: int = 0
    cache_saved_cost: float = 0.0
    prompt_build_time: float = 0.0
    validation_time: float = 0.0
    prompt_version: str = "1.0"
    prompt_hash: Optional[str] = None
    
    class Config:
        frozen = False  # Not frozen because metrics are accumulated by engine

class ReasoningTrace(BaseModel):
    """Lightweight trace object for debugging the reasoning pipeline"""
    mode: ReasoningMode
    optimization_latency: float = 0.0
    cache_status: str = "MISS"
    prompt_latency: float = 0.0
    provider_latency: float = 0.0
    validation_latency: float = 0.0
    validation_status: str = "SUCCESS"
    validation_errors: list[str] = Field(default_factory=list)
    stage: str = "REASONER" # For future multi-stage expansion (Reasoner -> Critic -> Reviewer)
    
    class Config:
        frozen = False
