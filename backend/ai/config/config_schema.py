from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from ..providers.provider_types import ProviderType
from .task_types import TaskType, SelectionStrategy

class AIConfig(BaseModel):
    """Schema for AI Routing configuration"""
    
    # Provider mapping per task
    task_routes: Dict[TaskType, ProviderType] = Field(default_factory=dict)
    
    # Default selection behaviors
    default_provider: ProviderType = ProviderType.UNKNOWN
    fallback_providers: List[ProviderType] = Field(default_factory=list)
    provider_priorities: Dict[ProviderType, int] = Field(default_factory=dict)
    
    # System settings
    selection_strategy: SelectionStrategy = SelectionStrategy.AUTOMATIC
    offline_mode: bool = False
    
    # Execution tuning
    temperature: float = 0.7
    max_tokens: int = 4096
    timeout: float = 30.0
    retry_count: int = 3
    
    class Config:
        frozen = True
