from typing import Dict, List, Type
from .base_provider import BaseProvider
from .provider_types import ProviderType
from .exceptions import ProviderNotFoundError

class ProviderRegistry:
    """Singleton registry for dynamic provider loading"""
    
    _instance = None
    _providers: Dict[ProviderType, Type[BaseProvider]] = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ProviderRegistry, cls).__new__(cls)
            cls._providers = {}
            cls._register_defaults()
        return cls._instance
        
    @classmethod
    def _register_defaults(cls):
        try:
            from .openai_provider import OpenAIProvider
            cls.register(ProviderType.OPENAI, OpenAIProvider)
        except ImportError as e:
            # Fallback if OpenAI SDK is not installed
            pass
            
        try:
            from .mock_provider import MockProvider
            cls.register(ProviderType.MOCK, MockProvider)
        except ImportError:
            pass
        
    @classmethod
    def register(cls, provider_type: ProviderType, provider_class: Type[BaseProvider]) -> None:
        """Register a new provider class"""
        if not issubclass(provider_class, BaseProvider):
            raise TypeError(f"Provider {provider_class.__name__} must inherit from BaseProvider")
        cls._providers[provider_type] = provider_class
        
    @classmethod
    def unregister(cls, provider_type: ProviderType) -> None:
        """Remove a provider from the registry"""
        if provider_type in cls._providers:
            del cls._providers[provider_type]
            
    @classmethod
    def get(cls, provider_type: ProviderType) -> Type[BaseProvider]:
        """Get a provider class by its type"""
        if not cls._providers:
            cls._register_defaults()
        if provider_type not in cls._providers:
            raise ProviderNotFoundError(f"Provider {provider_type} is not registered")
        return cls._providers[provider_type]
        
    @classmethod
    def list(cls) -> List[ProviderType]:
        """List all registered provider types"""
        if not cls._providers:
            cls._register_defaults()
        return list(cls._providers.keys())
        
    @classmethod
    def exists(cls, provider_type: ProviderType) -> bool:
        """Check if a provider is registered"""
        if not cls._providers:
            cls._register_defaults()
        return provider_type in cls._providers
