import time
from typing import Dict, Any, Optional
from .base_provider import BaseProvider
from .unified_response import UnifiedAIResponse
from .exceptions import ProviderInitializationError

class MockProvider(BaseProvider):
    """A deterministic mock provider for integration testing without external HTTP requests."""
    
    def __init__(self):
        self.is_initialized = False
        
    def initialize(self, config: Dict[str, Any]) -> bool:
        self.is_initialized = True
        return True
        
    def validate(self) -> bool:
        if not self.is_initialized:
            raise ProviderInitializationError("MockProvider not initialized")
        return True
        
    def get_metadata(self) -> 'ProviderMetadata':
        from .provider_metadata import ProviderMetadata, ProviderCapabilities
        return ProviderMetadata(
            provider_name="MockProvider",
            vendor="MockVendor",
            supports_local=True,
            capabilities=ProviderCapabilities(reasoning=True)
        )
        
    def analyze(self, ai_context: 'AIContext') -> UnifiedAIResponse:
        self.validate()
        
        # Simulate network latency
        time.sleep(0.05)
        
        return UnifiedAIResponse(
            summary="This is a mocked deterministic response for integration testing.",
            trend="BULLISH",
            recommendation="BUY",
            confidence=0.85,
            entry=1.1000,
            stop_loss=1.0950,
            take_profit=1.1100,
            risk_reward=2.0,
            reasoning=["Mock reason 1", "Mock reason 2"],
            warnings=[],
            metadata={"mocked": True},
            provider="MockProvider",
            model="mock-v1",
            latency_ms=50.0,
            prompt_tokens=10,
            completion_tokens=20,
            estimated_cost=0.0
        )
        
    def stream(self, ai_context: 'AIContext'):
        pass
        
    def cancel(self):
        pass
        
    def health_check(self) -> 'ProviderHealth':
        from .provider_metadata import ProviderHealth
        from .provider_types import ProviderStatus
        return ProviderHealth(status=ProviderStatus.HEALTHY, latency_ms=0)
        
    def shutdown(self) -> bool:
        self.is_initialized = False
        return True
