class ProviderException(Exception):
    """Base exception for all AI provider errors"""
    pass

class ProviderNotFoundError(ProviderException):
    """Raised when a requested provider is not registered"""
    pass

class ProviderInitializationError(ProviderException):
    """Raised when a provider fails to initialize"""
    pass

class ProviderExecutionError(ProviderException):
    """Raised when a provider fails during the analyze step"""
    pass

class ProviderTimeoutError(ProviderException):
    """Raised when a provider API call times out"""
    pass
