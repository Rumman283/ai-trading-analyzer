from pydantic import BaseModel, Field
from typing import Optional
from .provider_types import ProviderStatus

class ProviderCapabilities(BaseModel):
    """Features supported by a specific provider"""
    vision: bool = False
    reasoning: bool = False
    streaming: bool = False
    tool_calling: bool = False
    json_mode: bool = False
    image_input: bool = False
    audio_input: bool = False
    max_tokens: int = 4096
    context_window: int = 128000
    
    class Config:
        frozen = True

class ProviderMetadata(BaseModel):
    """Metadata describing a registered AI Provider"""
    provider_name: str
    provider_version: str = "1.0"
    vendor: str
    endpoint: str = "auto"
    supports_local: bool = False
    supports_cloud: bool = True
    capabilities: ProviderCapabilities = Field(default_factory=ProviderCapabilities)
    
    class Config:
        frozen = True

class ProviderHealth(BaseModel):
    """Structured health check result and telemetry tracking"""
    status: ProviderStatus
    latency_ms: Optional[float] = None
    message: str = ""
    error_count: int = 0
    availability: float = 100.0
    average_response_time: float = 0.0
    last_error: Optional[str] = None
    
    class Config:
        frozen = True
