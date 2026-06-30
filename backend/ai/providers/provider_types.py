from enum import Enum, auto

class ProviderType(str, Enum):
    OPENAI = "OPENAI"
    GEMINI = "GEMINI"
    CLAUDE = "CLAUDE"
    DEEPSEEK = "DEEPSEEK"
    GROK = "GROK"
    OPENROUTER = "OPENROUTER"
    OLLAMA = "OLLAMA"
    LMSTUDIO = "LMSTUDIO"
    CUSTOM = "CUSTOM"
    MOCK = "MOCK"
    UNKNOWN = "UNKNOWN"

class ProviderStatus(str, Enum):
    HEALTHY = "HEALTHY"
    DEGRADED = "DEGRADED"
    OFFLINE = "OFFLINE"
    INITIALIZING = "INITIALIZING"
