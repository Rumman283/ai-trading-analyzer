import unittest
from typing import Dict, Any

import sys
import os

# Allow direct imports for testing
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../backend')))

from ai.context_schema import AIContext, MetadataSchema
from ai.providers.base_provider import BaseProvider
from ai.providers.provider_types import ProviderType, ProviderStatus
from ai.providers.provider_metadata import ProviderMetadata, ProviderCapabilities, ProviderHealth
from ai.providers.unified_response import UnifiedAIResponse
from ai.providers.provider_registry import ProviderRegistry
from ai.providers.provider_manager import ProviderManager
from ai.providers.exceptions import ProviderExecutionError, ProviderInitializationError

# --- Mock Implementations ---

class MockSuccessfulProvider(BaseProvider):
    def initialize(self, config: Dict[str, Any]) -> bool:
        return True
        
    def analyze(self, ai_context: AIContext) -> UnifiedAIResponse:
        return UnifiedAIResponse(
            summary="Market looks bullish.",
            trend="BULLISH",
            confidence=85.5,
            recommendation="BUY"
        )
        
    def validate(self) -> bool:
        return True
        
    def health_check(self) -> ProviderHealth:
        return ProviderHealth(status=ProviderStatus.HEALTHY, latency_ms=42.0)
        
    def shutdown(self) -> None:
        pass
        
    def get_metadata(self) -> ProviderMetadata:
        return ProviderMetadata(
            provider_name="MockSuccess",
            vendor="Mock Inc"
        )

class MockCrashingProvider(BaseProvider):
    def initialize(self, config: Dict[str, Any]) -> bool:
        return True
        
    def analyze(self, ai_context: AIContext) -> UnifiedAIResponse:
        raise ProviderExecutionError("Rate limit exceeded")
        
    def validate(self) -> bool:
        return True
        
    def health_check(self) -> ProviderHealth:
        return ProviderHealth(status=ProviderStatus.DEGRADED)
        
    def shutdown(self) -> None:
        pass
        
    def get_metadata(self) -> ProviderMetadata:
        return ProviderMetadata(
            provider_name="MockCrash",
            vendor="Mock Inc"
        )

# --- Tests ---

class TestProviderFramework(unittest.TestCase):

    def setUp(self):
        ProviderRegistry._providers.clear() # Reset singleton
        
    def test_provider_registry(self):
        # Register mock providers
        ProviderRegistry.register(ProviderType.CUSTOM, MockSuccessfulProvider)
        self.assertTrue(ProviderRegistry.exists(ProviderType.CUSTOM))
        self.assertEqual(ProviderRegistry.get(ProviderType.CUSTOM), MockSuccessfulProvider)
        
        # List providers
        providers = ProviderRegistry.list()
        self.assertIn(ProviderType.CUSTOM, providers)
        
        # Unregister
        ProviderRegistry.unregister(ProviderType.CUSTOM)
        self.assertFalse(ProviderRegistry.exists(ProviderType.CUSTOM))

    def test_provider_manager_success(self):
        ProviderRegistry.register(ProviderType.CUSTOM, MockSuccessfulProvider)
        manager = ProviderManager()
        
        # Setup
        success = manager.set_active_provider(ProviderType.CUSTOM)
        self.assertTrue(success)
        self.assertEqual(manager.get_active_provider_type(), ProviderType.CUSTOM)
        
        # Health check
        health = manager.health_check()
        self.assertEqual(health.status, ProviderStatus.HEALTHY)
        
        # Analyze
        mock_context = AIContext(metadata=MetadataSchema(symbol="EURUSD", timeframe="1m", processing_timestamp=0.0))
        response = manager.analyze(mock_context)
        
        self.assertEqual(response.summary, "Market looks bullish.")
        self.assertEqual(response.trend, "BULLISH")
        self.assertEqual(response.recommendation, "BUY")
        self.assertEqual(len(response.warnings), 0)

    def test_provider_manager_failure_isolation(self):
        ProviderRegistry.register(ProviderType.UNKNOWN, MockCrashingProvider)
        manager = ProviderManager()
        manager.set_active_provider(ProviderType.UNKNOWN)
        
        mock_context = AIContext(metadata=MetadataSchema(symbol="EURUSD", timeframe="1m", processing_timestamp=0.0))
        
        # Should not crash, should return warnings in unified response
        response = manager.analyze(mock_context)
        
        self.assertEqual(response.trend, "NEUTRAL")  # Default fallback
        self.assertGreater(len(response.warnings), 0)
        self.assertIn("PROVIDER_ERROR: Rate limit exceeded", response.warnings[0])

    def test_provider_manager_no_provider(self):
        manager = ProviderManager()
        mock_context = AIContext(metadata=MetadataSchema(symbol="EURUSD", timeframe="1m", processing_timestamp=0.0))
        
        response = manager.analyze(mock_context)
        self.assertIn("NO_PROVIDER_SELECTED", response.warnings[0])

if __name__ == '__main__':
    unittest.main()
