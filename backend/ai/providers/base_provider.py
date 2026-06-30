from abc import ABC, abstractmethod
from typing import Any, Dict
from ..context_schema import AIContext
from .unified_response import UnifiedAIResponse
from .provider_metadata import ProviderMetadata, ProviderHealth

class BaseProvider(ABC):
    """Abstract interface enforcing identical methods across all providers"""
    
    @abstractmethod
    def initialize(self, config: Dict[str, Any]) -> bool:
        """Initialize the provider (load keys, setups SDKs, etc.)"""
        pass
        
    @abstractmethod
    def analyze(self, ai_context: AIContext) -> UnifiedAIResponse:
        """Execute the AI model inference using the unified AIContext"""
        pass
        
    @abstractmethod
    def validate(self) -> bool:
        """Validate that the provider is properly configured to run"""
        pass
        
    @abstractmethod
    def health_check(self) -> ProviderHealth:
        """Ping the provider backend and return health status"""
        pass
        
    @abstractmethod
    def stream(self, ai_context: AIContext) -> Any:
        """Stream the AI model inference (future support)"""
        pass
        
    @abstractmethod
    def cancel(self) -> None:
        """Cancel an ongoing request (future support)"""
        pass
        
    @abstractmethod
    def shutdown(self) -> None:
        """Cleanly close any resources, sessions, or connections"""
        pass
        
    @abstractmethod
    def get_metadata(self) -> ProviderMetadata:
        """Return the capabilities and metadata of this provider"""
        pass
