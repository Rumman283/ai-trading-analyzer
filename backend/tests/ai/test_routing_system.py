import unittest
import sys
import os

# Allow direct imports for testing
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../backend')))

from typing import Dict, Any
from ai.context_schema import AIContext, MetadataSchema
from ai.providers.base_provider import BaseProvider
from ai.providers.provider_types import ProviderType, ProviderStatus
from ai.providers.provider_metadata import ProviderMetadata, ProviderCapabilities, ProviderHealth
from ai.providers.unified_response import UnifiedAIResponse
from ai.providers.provider_registry import ProviderRegistry
from ai.providers.exceptions import ProviderExecutionError
from ai.config.task_types import TaskType, SelectionStrategy
from ai.config.config_schema import AIConfig
from ai.config.config_manager import ConfigManager
from ai.config.routing_engine import RoutingEngine

class MockVisionProvider(BaseProvider):
    def initialize(self, config: Dict[str, Any]) -> bool: return True
    def analyze(self, ai_context: AIContext) -> UnifiedAIResponse:
        return UnifiedAIResponse(summary="Vision Success")
    def validate(self) -> bool: return True
    def health_check(self) -> ProviderHealth: return ProviderHealth(status=ProviderStatus.HEALTHY)
    def shutdown(self) -> None: pass
    def get_metadata(self) -> ProviderMetadata:
        return ProviderMetadata(provider_name="MockVision", vendor="Mock", capabilities=ProviderCapabilities(vision=True))

class MockFailingProvider(BaseProvider):
    def initialize(self, config: Dict[str, Any]) -> bool: return True
    def analyze(self, ai_context: AIContext) -> UnifiedAIResponse:
        raise ProviderExecutionError("Simulated API Crash")
    def validate(self) -> bool: return True
    def health_check(self) -> ProviderHealth: return ProviderHealth(status=ProviderStatus.DEGRADED)
    def shutdown(self) -> None: pass
    def get_metadata(self) -> ProviderMetadata:
        return ProviderMetadata(provider_name="MockFailing", vendor="Mock", capabilities=ProviderCapabilities(reasoning=True))

class MockFallbackReasoningProvider(BaseProvider):
    def initialize(self, config: Dict[str, Any]) -> bool: return True
    def analyze(self, ai_context: AIContext) -> UnifiedAIResponse:
        return UnifiedAIResponse(summary="Fallback Success")
    def validate(self) -> bool: return True
    def health_check(self) -> ProviderHealth: return ProviderHealth(status=ProviderStatus.HEALTHY)
    def shutdown(self) -> None: pass
    def get_metadata(self) -> ProviderMetadata:
        return ProviderMetadata(provider_name="MockFallback", vendor="Mock", capabilities=ProviderCapabilities(reasoning=True), supports_local=True)

class TestRoutingSystem(unittest.TestCase):
    def setUp(self):
        ProviderRegistry._providers.clear()
        ProviderRegistry.register(ProviderType.GEMINI, MockVisionProvider)
        ProviderRegistry.register(ProviderType.OPENAI, MockFailingProvider)
        ProviderRegistry.register(ProviderType.OLLAMA, MockFallbackReasoningProvider)
        
        self.config_manager = ConfigManager()
        self.config_manager.clear_overrides()

    def test_capability_routing(self):
        # Configure routing explicitly or automatically
        self.config_manager.set_override("task_routes", {TaskType.VISION: ProviderType.GEMINI})
        engine = RoutingEngine(self.config_manager)
        
        ctx = AIContext(metadata=MetadataSchema(symbol="TEST", timeframe="1m", processing_timestamp=0))
        resp = engine.execute_task(TaskType.VISION, ctx)
        
        self.assertEqual(resp.summary, "Vision Success")

    def test_fallback_cascade(self):
        # Configure OPENAI as primary reasoning, but OLLAMA as fallback
        self.config_manager.set_override("task_routes", {TaskType.REASONING: ProviderType.OPENAI})
        self.config_manager.set_override("fallback_providers", [ProviderType.OLLAMA])
        
        engine = RoutingEngine(self.config_manager)
        ctx = AIContext(metadata=MetadataSchema(symbol="TEST", timeframe="1m", processing_timestamp=0))
        
        # OPENAI will crash, it should cascade to OLLAMA
        resp = engine.execute_task(TaskType.REASONING, ctx)
        
        self.assertEqual(resp.summary, "Fallback Success")
        self.assertEqual(engine.routing_history[0]["status"], "FAILED")
        self.assertEqual(engine.routing_history[0]["provider"], ProviderType.OPENAI)
        self.assertEqual(engine.routing_history[1]["status"], "SUCCESS")
        self.assertEqual(engine.routing_history[1]["provider"], ProviderType.OLLAMA)
        
    def test_offline_mode(self):
        self.config_manager.set_override("offline_mode", True)
        engine = RoutingEngine(self.config_manager)
        
        # In offline mode, OLLAMA is the only local provider
        # Assuming AUTOMATIC strategy selects OLLAMA
        ctx = AIContext(metadata=MetadataSchema(symbol="TEST", timeframe="1m", processing_timestamp=0))
        resp = engine.execute_task(TaskType.REASONING, ctx)
        
        self.assertEqual(resp.summary, "Fallback Success")
        self.assertEqual(engine.get_status()["current_provider"], ProviderType.OLLAMA)

if __name__ == '__main__':
    unittest.main()
