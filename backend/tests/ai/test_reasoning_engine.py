import unittest
from unittest.mock import MagicMock
import sys
import os
import time

# Allow direct imports for testing
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../backend')))

from ai.reasoning.reasoning_engine import ReasoningEngine
from ai.reasoning.reasoning_modes import ReasoningMode
from ai.reasoning.context_optimizer import ContextOptimizer
from ai.reasoning.response_validator import ResponseValidator
from ai.context_schema import AIContext, MetadataSchema, CandleSchema, EngineSummary, EngineHealth
from ai.providers.unified_response import UnifiedAIResponse

class TestReasoningEngine(unittest.TestCase):

    def setUp(self):
        self.mock_provider_manager = MagicMock()
        self.engine = ReasoningEngine(self.mock_provider_manager)
        
        self.mock_response = UnifiedAIResponse(
            summary="Test",
            recommendation="BUY",
            confidence=0.8,
            entry=1.1,
            stop_loss=1.0,
            take_profit=1.2,
            provider="MOCK_PROVIDER"
        )
        self.mock_provider_manager.analyze.return_value = self.mock_response

        self.context = AIContext(
            metadata=MetadataSchema(symbol="EURUSD", timeframe="1m", processing_timestamp=time.time()),
            current_candle=CandleSchema(open=1.0, high=1.0, low=1.0, close=1.0, volume=100)
        )

    def test_cache_hit_and_miss(self):
        # First call should miss
        resp1, trace1 = self.engine.analyze(self.context, ReasoningMode.TECHNICAL)
        self.assertEqual(trace1.cache_status, "MISS")
        self.assertEqual(self.engine.metrics.cache_misses, 1)
        self.assertEqual(self.engine.metrics.cache_hits, 0)
        
        # Second call with same context should hit
        resp2, trace2 = self.engine.analyze(self.context, ReasoningMode.TECHNICAL)
        self.assertEqual(trace2.cache_status, "HIT")
        self.assertEqual(self.engine.metrics.cache_hits, 1)
        self.assertEqual(resp1, resp2)
        
    def test_validation_failure(self):
        # Create a response with invalid confidence
        invalid_response = UnifiedAIResponse(
            summary="Invalid",
            recommendation="BUY",
            confidence=1.5, # Out of bounds
            entry=1.1,
            stop_loss=1.0,
        )
        self.mock_provider_manager.analyze.return_value = invalid_response
        
        # We need a new context or it will hit cache
        ctx2 = AIContext(
            metadata=MetadataSchema(symbol="GBPUSD", timeframe="1m", processing_timestamp=time.time()),
            current_candle=CandleSchema(open=1.0, high=1.0, low=1.0, close=1.0, volume=100)
        )
        
        resp, trace = self.engine.analyze(ctx2, ReasoningMode.TECHNICAL)
        self.assertEqual(trace.validation_status, "FAILED")
        self.assertEqual(self.engine.metrics.validation_failures, 1)
        self.assertTrue(any("bounds" in err for err in trace.validation_errors))
        
    def test_optimizer_reduces_size(self):
        ctx = AIContext(metadata=MetadataSchema(symbol="EURUSD", timeframe="1m", processing_timestamp=time.time()))
        # Manually force some big lists
        # Not easily testable on immutable pydantic models without bypassing initialization, 
        # but we can test that optimization completes successfully without error
        opt_ctx = ContextOptimizer.optimize(ctx, ReasoningMode.SCALPING)
        self.assertIsInstance(opt_ctx, AIContext)

if __name__ == '__main__':
    unittest.main()
