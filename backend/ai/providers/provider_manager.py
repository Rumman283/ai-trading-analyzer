import time
import traceback
from typing import Optional, Dict, Any

from ..context_schema import AIContext
from .base_provider import BaseProvider
from .provider_types import ProviderType, ProviderStatus
from .provider_metadata import ProviderHealth
from .provider_registry import ProviderRegistry
from .unified_response import UnifiedAIResponse
from .exceptions import ProviderException, ProviderInitializationError, ProviderExecutionError

class ProviderManager:
    """Manages the active provider and gracefully handles API failures"""
    
    def __init__(self):
        self._active_provider: Optional[BaseProvider] = None
        self._active_provider_type: Optional[ProviderType] = None
        
    def set_active_provider(self, provider_type: ProviderType, config: Dict[str, Any] = None) -> bool:
        """Switch to a new provider dynamically"""
        if not ProviderRegistry.exists(provider_type):
            raise ProviderInitializationError(f"Cannot select unregistered provider: {provider_type}")
            
        provider_class = ProviderRegistry.get(provider_type)
        provider_instance = provider_class()
        
        # Shutdown existing gracefully
        if self._active_provider:
            try:
                self._active_provider.shutdown()
            except Exception:
                pass 
                
        # Initialize new provider
        if provider_instance.initialize(config or {}):
            self._active_provider = provider_instance
            self._active_provider_type = provider_type
            return True
        return False

    def get_active_provider_type(self) -> Optional[ProviderType]:
        return self._active_provider_type

    def health_check(self) -> ProviderHealth:
        """Check health of the current provider"""
        if not self._active_provider:
            return ProviderHealth(status=ProviderStatus.OFFLINE, message="No active provider selected")
        try:
            return self._active_provider.health_check()
        except Exception as e:
            return ProviderHealth(status=ProviderStatus.DEGRADED, message=f"Health check failed: {str(e)}")

    def analyze(self, ai_context: AIContext) -> UnifiedAIResponse:
        """Execute analyze while insulating the pipeline from raw provider crashes"""
        t0 = time.time()
        
        if not self._active_provider:
            return UnifiedAIResponse(
                warnings=["NO_PROVIDER_SELECTED: Cannot perform analysis"],
                latency_ms=(time.time() - t0) * 1000
            )
            
        try:
            response = self._active_provider.analyze(ai_context)
            # Ensure the latency metric gets appended if it's missing
            if response.latency_ms == 0.0:
                response = response.model_copy(update={'latency_ms': (time.time() - t0) * 1000})
            return response
            
        except ProviderException as pe:
            # Expected provider framework errors
            return UnifiedAIResponse(
                warnings=[f"PROVIDER_ERROR: {str(pe)}"],
                latency_ms=(time.time() - t0) * 1000
            )
            
        except Exception as e:
            # Unexpected SDK crashes (e.g., openai timeouts)
            return UnifiedAIResponse(
                warnings=[f"PROVIDER_CRASH: {str(e)}", traceback.format_exc()],
                latency_ms=(time.time() - t0) * 1000
            )
