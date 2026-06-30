from typing import List, Optional
from ..providers.provider_types import ProviderType
from ..providers.provider_registry import ProviderRegistry
from .config_schema import AIConfig

class FallbackManager:
    """Manages cascading fallbacks when primary provider fails"""
    
    @staticmethod
    def get_fallback_chain(failed_provider: ProviderType, config: AIConfig) -> List[ProviderType]:
        """Returns a list of providers to try next, filtering out offline ones if offline_mode is True"""
        chain = []
        for p in config.fallback_providers:
            if p == failed_provider:
                continue
                
            if not ProviderRegistry.exists(p):
                continue
                
            if config.offline_mode:
                if not ProviderRegistry.get(p)().get_metadata().supports_local:
                    continue
                    
            chain.append(p)
            
        return chain
