import unittest
import sys
import os

# Ensure backend root and orchestrator are in sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../orchestrator')))

from orchestrator.pipeline import Pipeline
from orchestrator.orchestrator import EngineManager, EventBus
from ai.providers.provider_registry import ProviderRegistry
from ai.providers.provider_types import ProviderType
from ai.providers.mock_provider import MockProvider

class TestPipelineIntegration(unittest.TestCase):
    def setUp(self):
        # Ensure MOCK provider is registered for tests
        try:
            ProviderRegistry.register(ProviderType.MOCK, MockProvider)
        except Exception:
            pass
            
        self.bus = EventBus()
        self.em = EngineManager(self.bus)
        self.pipeline = Pipeline(self.em, self.bus)
        
    def test_pipeline_end_to_end(self):
        mock_ohlc = [
            {"index": 0, "open": 100, "high": 105, "low": 95, "close": 104},
            {"index": 1, "open": 104, "high": 108, "low": 102, "close": 106},
            {"index": 2, "open": 106, "high": 115, "low": 105, "close": 114}
        ]
        
        results = self.pipeline.process_frame_data(mock_ohlc)
        
        self.assertIsNotNone(results, "Pipeline results should not be None")
        
        # Verify legacy engines ran
        self.assertIn("market_structure", results)
        self.assertIn("smc", results)
        self.assertIn("ai_context", results)
        
        # Verify new Reasoning Engine ran
        self.assertIn("reasoning", results)
        self.assertIn("routing", results)
        
        # Verify Provider output
        reasoning_output = results["reasoning"]["response"]
        self.assertEqual(reasoning_output["provider"], "MockProvider")
        self.assertEqual(reasoning_output["trend"], "BULLISH")
        self.assertEqual(reasoning_output["recommendation"], "BUY")
        self.assertEqual(reasoning_output["confidence"], 0.85)
        
        # Verify Routing Output
        routing_output = results["routing"]
        self.assertEqual(routing_output["active_provider"], "MockProvider")
        self.assertTrue(routing_output["offline_mode"])
        
        # Verify Trace/Metrics
        trace = results["reasoning"]["trace"]
        self.assertEqual(trace["validation_status"], "SUCCESS")
        
if __name__ == "__main__":
    unittest.main()
