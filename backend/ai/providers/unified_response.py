from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class UnifiedAIResponse(BaseModel):
    """Unified Response schema strictly enforced across all AI providers"""
    
    # Core trading elements
    summary: str = ""
    trend: str = "NEUTRAL"
    confidence: float = 0.0
    entry: Optional[float] = None
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    risk_reward: Optional[float] = None
    recommendation: str = "WAIT"
    
    # Detailed analysis
    reasoning: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    
    # Extended metadata per architectural improvements
    metadata: Dict[str, Any] = Field(default_factory=dict)
    schema_version: str = "1.0"
    provider_version: str = "unknown"
    response_version: str = "1.0"
    
    # Telemetry
    latency_ms: float = 0.0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    estimated_cost: float = 0.0
    
    # Extended Telemetry
    provider: str = "unknown"
    model: str = "unknown"
    request_id: Optional[str] = None
    response_id: Optional[str] = None
    retry_count: int = 0
    finish_reason: Optional[str] = None
    cache_hit: bool = False
    
    class Config:
        frozen = True
